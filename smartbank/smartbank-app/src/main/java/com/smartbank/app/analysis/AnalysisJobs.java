package com.smartbank.app.analysis;

import org.springframework.stereotype.Service;

import java.io.BufferedReader;
import java.io.File;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Instant;
import java.util.ArrayList;
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.concurrent.atomic.AtomicReference;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/**
 * Predefined, controlled operations started from the "GraphOracle-AI Analysis" pages.
 *
 * <p>Only two fixed command lines exist (no user-supplied argument reaches a shell): the JUnit regression tests of
 * smartbank-core through the Maven wrapper, and the GraphOracle-AI engine through {@code docker compose run --rm
 * graphoracle}. The variant is chosen from a whitelist. One job at a time. The browser never gets a shell or the
 * Docker socket; it only reads the job status and log lines.</p>
 */
@Service
public class AnalysisJobs {

    public enum Type { JUNIT, GRAPHORACLE }

    private static final Set<String> VARIANTS = Set.of("correct", "defective");
    private static final Pattern RUN_DIR = Pattern.compile("reports in (?:/smartbank/)?(\\S*reports/docker/[^\\s]+)");

    private final Path root;
    private final AtomicReference<Map<String, Object>> current = new AtomicReference<>();

    public AnalysisJobs(AnalysisFiles files) {
        this.root = files.root();
    }

    public Map<String, Object> current() {
        Map<String, Object> j = current.get();
        if (j == null) {
            return Map.of("state", "none");
        }
        synchronized (j) {
            Map<String, Object> copy = new LinkedHashMap<>(j);
            @SuppressWarnings("unchecked") List<String> lines = (List<String>) j.get("log");
            copy.put("log", new ArrayList<>(lines.subList(Math.max(0, lines.size() - 400), lines.size())));
            return copy;
        }
    }

    public synchronized Map<String, Object> start(Type type, String variant) {
        Map<String, Object> cur = current.get();
        if (cur != null && "running".equals(cur.get("state"))) {
            throw new IllegalStateException("a job is already running");
        }
        if (type == Type.JUNIT && !VARIANTS.contains(variant)) {
            throw new IllegalArgumentException("variant must be correct or defective");
        }
        boolean win = System.getProperty("os.name").toLowerCase().contains("win");
        List<String> cmd = new ArrayList<>();
        if (type == Type.JUNIT) {
            if (win) {
                cmd.addAll(List.of("cmd.exe", "/c", root.resolve("mvnw.cmd").toString()));
            } else {
                cmd.addAll(List.of("sh", root.resolve("mvnw").toString()));
            }
            cmd.addAll(List.of("-B", "-pl", "smartbank-core", "test", "-Dmaven.test.failure.ignore=true"));
            if ("defective".equals(variant)) {
                cmd.add("-Pdefective");
            }
        } else {
            cmd.addAll(List.of("docker", "compose", "run", "--rm", "graphoracle"));
        }
        Map<String, Object> job = Collections.synchronizedMap(new LinkedHashMap<>());
        job.put("type", type.name());
        job.put("variant", type == Type.JUNIT ? variant : "defective,correct");
        job.put("command", String.join(" ", cmd));
        job.put("state", "running");
        job.put("started", Instant.now().toString());
        job.put("log", Collections.synchronizedList(new ArrayList<String>()));
        current.set(job);
        Thread t = new Thread(() -> run(job, cmd), "analysis-job");
        t.setDaemon(true);
        t.start();
        return current();
    }

    @SuppressWarnings("unchecked")
    private void run(Map<String, Object> job, List<String> cmd) {
        List<String> log = (List<String>) job.get("log");
        long t0 = System.currentTimeMillis();
        try {
            ProcessBuilder pb = new ProcessBuilder(cmd).directory(root.toFile()).redirectErrorStream(true);
            if (System.getenv("JAVA_HOME") == null) {
                pb.environment().put("JAVA_HOME", System.getProperty("java.home"));
            }
            Process p = pb.start();
            try (BufferedReader r = new BufferedReader(new InputStreamReader(p.getInputStream(), StandardCharsets.UTF_8))) {
                String line;
                while ((line = r.readLine()) != null) {
                    log.add(line);
                    Matcher m = RUN_DIR.matcher(line);
                    if (m.find()) {
                        job.put("run_dir", m.group(1).replace("\\", "/"));
                    }
                }
            }
            int rc = p.waitFor();
            job.put("exit_code", rc);
            job.put("state", rc == 0 ? "succeeded" : "failed");
            if ("JUNIT".equals(job.get("type")) && rc == 0) {
                job.put("surefire", surefire(t0));   // only reports written by this job
            }
        } catch (Exception e) {
            log.add("ERROR " + e);
            job.put("state", "failed");
            job.put("error", e.getMessage() + (e instanceof java.io.IOException ? " (is Docker / the Maven wrapper available on this host?)" : ""));
        }
        job.put("seconds", (System.currentTimeMillis() - t0) / 1000.0);
        job.put("finished", Instant.now().toString());
    }

    private Map<String, Object> surefire(long since) {
        Map<String, Object> out = new LinkedHashMap<>();
        File dir = root.resolve("smartbank-core/target/surefire-reports").toFile();
        File[] xs = dir.listFiles((d, n) -> n.startsWith("TEST-") && n.endsWith(".xml") && new File(d, n).lastModified() >= since);
        if (xs == null) {
            return out;
        }
        Pattern a = Pattern.compile("<testsuite[^>]*?tests=\"(\\d+)\"[^>]*?errors=\"(\\d+)\"[^>]*?skipped=\"(\\d+)\"[^>]*?failures=\"(\\d+)\"");
        Pattern c = Pattern.compile("<testcase name=\"([^\"]+)\"[^>]*?(/>|>\\s*<(failure|error)[^>]*?(?:message=\"([^\"]*)\")?)");
        for (File x : xs) {
            try {
                String s = Files.readString(x.toPath(), StandardCharsets.UTF_8);
                Matcher m = a.matcher(s);
                if (m.find()) {
                    out.put("tests", m.group(1)); out.put("errors", m.group(2));
                    out.put("skipped", m.group(3)); out.put("failures", m.group(4));
                }
                List<Map<String, String>> cases = new ArrayList<>();
                Matcher k = c.matcher(s);
                while (k.find()) {
                    cases.add(Map.of("test", k.group(1), "outcome", k.group(3) == null ? "PASS" : k.group(3).toUpperCase(),
                            "message", k.group(4) == null ? "" : k.group(4)));
                }
                out.put("cases", cases);
            } catch (Exception ignored) {
                // report what could be read
            }
        }
        return out;
    }
}
