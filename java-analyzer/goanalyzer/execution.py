"""Isolated compilation and execution of Java tests.

Every compile/run happens in a disposable working directory, in a separate JVM
subprocess, with a wall-clock timeout and a bounded heap. In the Docker deployment the
`java-runner` service additionally has no network, a read-only root filesystem, a
tmpfs work area and CPU/memory quotas (docker-compose.yml). User code is never executed
inside the API processes.
"""
from __future__ import annotations

import json
import os
import resource
import shutil
import subprocess
import time
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

ROOT = Path(__file__).resolve().parents[1]
RUNTIME_SRC = ROOT / "runtime"


def _env_path(name: str, default: str) -> Path:
    return Path(os.environ.get(name, default))


# Defects4J subjects require Java 8 semantics (e.g. SystemUtils version parsing, locale data).
JDK_HOME = _env_path("GO_JDK_HOME", "/opt/tools/jdk8u432-b06")
JARS = _env_path("GO_JARS", "/opt/tools/jars")
JACOCO = _env_path("GO_JACOCO", "/opt/tools/jacoco/lib")


def java_bin(tool: str) -> str:
    p = JDK_HOME / "bin" / tool
    return str(p) if p.exists() else tool


def _release_flags(release: str) -> list[str]:
    """`--release` exists only from JDK 9; JDK 8 compiles natively for 8."""
    if (JDK_HOME / "jre").exists():  # JDK 8 layout
        return []
    return ["--release", release]


def classpath_jars() -> list[str]:
    return [str(p) for p in sorted(JARS.glob("*.jar"))]


@dataclass
class ProcResult:
    returncode: int
    stdout: str
    stderr: str
    seconds: float
    timed_out: bool = False


def _limits():  # applied in the child before exec
    try:
        resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
        resource.setrlimit(resource.RLIMIT_FSIZE, (512 * 2**20, 512 * 2**20))
    except Exception:
        pass


def run(cmd: list[str], cwd: Optional[Path] = None, timeout: int = 180) -> ProcResult:
    t0 = time.time()
    env = {k: v for k, v in os.environ.items() if k not in ("CLASSPATH",)}
    try:
        p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout,
                           preexec_fn=_limits, env=env, errors="replace")
        return ProcResult(p.returncode, p.stdout, p.stderr, time.time() - t0)
    except subprocess.TimeoutExpired as e:
        return ProcResult(-9, str(e.stdout or ""), str(e.stderr or ""), time.time() - t0, True)


def runtime_classes(build_dir: Path) -> Path:
    out = build_dir / "go-runtime"
    if not (out / "org/graphoracle/GORunner.class").exists():
        out.mkdir(parents=True, exist_ok=True)
        srcs = [str(p) for p in (RUNTIME_SRC / "org/graphoracle").glob("*.java")]
        r = run([java_bin("javac"), "-nowarn"] + _release_flags("8") + ["-cp", ":".join(classpath_jars()),
                 "-d", str(out)] + srcs)
        if r.returncode != 0:
            raise RuntimeError("runtime compile failed: " + r.stderr[-2000:])
    return out


def compile_tests(test_files: list[Path], sourcepath: list[Path], out: Path, runtime: Path,
                  release: str = "8", encoding: str = "UTF-8") -> ProcResult:
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    cmd = [java_bin("javac"), "-nowarn", "-g", "-encoding", encoding] + _release_flags(release) + [
           "-proc:none", "-implicit:class",
           "-sourcepath", ":".join(str(p) for p in sourcepath),
           "-cp", ":".join(classpath_jars() + [str(runtime)]), "-d", str(out)] + [str(f) for f in test_files]
    r = run(cmd, timeout=300)
    if r.returncode != 0 and encoding == "UTF-8" and "unmappable character" in r.stderr:
        return compile_tests(test_files, sourcepath, out, runtime, release, "ISO-8859-1")
    return r


JVM_FLAGS = ["-Xmx768m", "-Xss4m", "-Duser.language=en",
             "-Duser.country=US", "-Duser.timezone=America/Los_Angeles", "-Dfile.encoding=UTF-8"]


def run_tests(classes: Path, runtime: Path, tests: list[str], out_jsonl: Path,
              jacoco_exec: Optional[Path] = None, timeout: int = 180) -> tuple[list[dict], ProcResult]:
    if out_jsonl.exists():
        out_jsonl.unlink()
    cmd = [java_bin("java")] + JVM_FLAGS
    if jacoco_exec is not None:
        cmd.append(f"-javaagent:{JACOCO / 'jacocoagent.jar'}=destfile={jacoco_exec},excludes=org.graphoracle.*")
    cmd += ["-cp", ":".join([str(classes), str(runtime)] + classpath_jars()),
            "org.graphoracle.GORunner", str(out_jsonl)] + tests
    r = run(cmd, timeout=timeout)
    recs = []
    if out_jsonl.exists():
        for ln in out_jsonl.read_text(errors="replace").splitlines():
            try:
                recs.append(json.loads(ln))
            except json.JSONDecodeError:
                pass
    return recs, r


def jacoco_lines(exec_file: Path, classes: Path, sources: Path, work: Path) -> dict[str, dict[int, tuple[int, int, int, int]]]:
    """Return {source_path: {line: (missed_instr, covered_instr, missed_branches, covered_branches)}}."""
    xml = work / "jacoco.xml"
    r = run([java_bin("java"), "-jar", str(JACOCO / "jacococli.jar"), "report", str(exec_file),
             "--classfiles", str(classes), "--sourcefiles", str(sources), "--xml", str(xml)], timeout=120)
    if r.returncode != 0 or not xml.exists():
        return {}
    out: dict[str, dict[int, tuple[int, int, int, int]]] = {}
    root = ET.parse(xml).getroot()
    for pkg in root.iter("package"):
        pname = pkg.get("name")
        for sf in pkg.iter("sourcefile"):
            key = f"{pname}/{sf.get('name')}"
            lines = {}
            for ln in sf.iter("line"):
                lines[int(ln.get("nr"))] = (int(ln.get("mi")), int(ln.get("ci")), int(ln.get("mb")), int(ln.get("cb")))
            out[key] = lines
    return out
