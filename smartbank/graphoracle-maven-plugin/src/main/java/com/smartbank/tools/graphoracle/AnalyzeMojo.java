package com.smartbank.tools.graphoracle;

import org.apache.maven.execution.MavenSession;
import org.apache.maven.plugin.AbstractMojo;
import org.apache.maven.plugin.MojoExecutionException;
import org.apache.maven.plugin.MojoFailureException;
import org.apache.maven.plugins.annotations.Component;
import org.apache.maven.plugins.annotations.Mojo;
import org.apache.maven.plugins.annotations.Parameter;
import org.apache.maven.project.MavenProject;
import org.apache.maven.rtinfo.RuntimeInformation;

import java.io.BufferedReader;
import java.io.File;
import java.io.IOException;
import java.io.InputStreamReader;
import java.io.Writer;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardCopyOption;
import java.time.Instant;
import java.time.ZoneOffset;
import java.time.format.DateTimeFormatter;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import java.util.stream.Stream;

/**
 * {@code mvn graphoracle:analyze} - verifies the candidate test oracles of the current Maven project with the
 * frozen GraphOracle-AI semantic-evidence verifier (SEV).
 *
 * <p>The plugin is an external integration adapter. It detects the project, discovers sources and candidate tests,
 * collects existing Surefire results, then delegates the analysis to the GraphOracle-AI engine through
 * {@code graphoracle-bridge/run_analysis.py} - either inside the Docker service defined in {@code docker-compose.yml}
 * ({@code mode=docker}, default; required on Windows) or with a local Python environment ({@code mode=local},
 * Linux/macOS). The engine extracts the assertions, executes the tests, extracts CFGs, checks the SHA-256 of the
 * frozen model and produces the probabilities and decisions. The plugin contains no model code, weights or
 * thresholds and never modifies the engine's outputs; it only reports them.</p>
 */
@Mojo(name = "analyze", aggregator = true, requiresProject = true, threadSafe = true)
public class AnalyzeMojo extends AbstractMojo {

    @Parameter(defaultValue = "${session}", readonly = true, required = true)
    private MavenSession session;

    @Parameter(defaultValue = "${project}", readonly = true, required = true)
    private MavenProject project;

    @Component
    private RuntimeInformation runtime;

    /** docker (engine in the Docker Compose service) or local (python on this machine, Linux/macOS). */
    @Parameter(property = "graphoracle.mode", defaultValue = "docker")
    private String mode;

    /** Implementations under test, comma separated: defective, correct. */
    @Parameter(property = "graphoracle.variants", defaultValue = "defective,correct")
    private String variants;

    /** Root of the candidate JUnit test sources analysed by GraphOracle-AI. */
    @Parameter(property = "graphoracle.oracles", defaultValue = "${project.basedir}/graphoracle-oracles/src/test/java")
    private File oraclesDirectory;

    /** Parent of the per-run report directories (must be inside the project, it is mounted in the container). */
    @Parameter(property = "graphoracle.reports", defaultValue = "${project.basedir}/reports/maven")
    private File reportsDirectory;

    @Parameter(property = "graphoracle.composeFile", defaultValue = "${project.basedir}/docker-compose.yml")
    private File composeFile;

    @Parameter(property = "graphoracle.service", defaultValue = "graphoracle")
    private String service;

    @Parameter(property = "graphoracle.docker", defaultValue = "docker")
    private String dockerExecutable;

    /** local mode only. */
    @Parameter(property = "graphoracle.python", defaultValue = "python3")
    private String python;

    /** local mode only: checkout of the GraphOracle-AI repository (GRAPHORACLE_HOME). */
    @Parameter(property = "graphoracle.home")
    private File graphoracleHome;

    /** Optional run identifier; default: UTC timestamp + "-maven". */
    @Parameter(property = "graphoracle.runId")
    private String runId;

    @Parameter(property = "graphoracle.skip", defaultValue = "false")
    private boolean skip;

    @Override
    public void execute() throws MojoExecutionException, MojoFailureException {
        if (skip) {
            getLog().info("GraphOracle-AI analysis skipped (graphoracle.skip=true)");
            return;
        }
        long t0 = System.currentTimeMillis();
        Path base = project.getBasedir().toPath().toAbsolutePath().normalize();
        for (String v : variants.split(",")) {
            String t = v.trim();
            if (!t.equals("defective") && !t.equals("correct")) {
                throw new MojoFailureException("Unsupported variant '" + t + "' (allowed: defective, correct)");
            }
        }
        if (!mode.equals("docker") && !mode.equals("local")) {
            throw new MojoFailureException("graphoracle.mode must be 'docker' or 'local'");
        }
        Map<String, Object> report = new LinkedHashMap<>();
        report.put("label", "Independent educational demonstration - not part of the original scientific benchmark.");
        report.put("plugin", "com.smartbank.tools:graphoracle-maven-plugin:1.0.0");
        report.put("maven_version", runtime.getMavenVersion());
        report.put("java_version", System.getProperty("java.version"));
        report.put("java_vendor", System.getProperty("java.vendor"));
        report.put("os", System.getProperty("os.name") + " " + System.getProperty("os.version") + " " + System.getProperty("os.arch"));
        report.put("mode", mode);

        // 1. Maven project detection -------------------------------------------------------------------------
        info("[1/7] Maven project: " + project.getGroupId() + ":" + project.getArtifactId() + ":" + project.getVersion()
                + " (packaging " + project.getPackaging() + ", " + session.getProjects().size() + " reactor project(s))");
        List<Map<String, Object>> modules = new ArrayList<>();
        try {
            for (MavenProject p : session.getProjects()) {
                Map<String, Object> m = new LinkedHashMap<>();
                m.put("artifactId", p.getArtifactId());
                m.put("packaging", p.getPackaging());
                long main = 0, test = 0;
                for (String r : p.getCompileSourceRoots()) {
                    main += OracleScanner.countJavaFiles(Path.of(r));
                }
                for (String r : p.getTestCompileSourceRoots()) {
                    test += OracleScanner.countJavaFiles(Path.of(r));
                }
                m.put("main_java_files", main);
                m.put("test_java_files", test);
                Path alt = p.getBasedir().toPath().resolve("src/defective/java");
                if (Files.isDirectory(alt)) {
                    m.put("defective_variant_java_files", OracleScanner.countJavaFiles(alt));
                }
                modules.add(m);
                // 2. Java source discovery
                info("[2/7] Sources of " + p.getArtifactId() + ": " + main + " main, " + test + " test Java files"
                        + (m.containsKey("defective_variant_java_files") ? ", " + m.get("defective_variant_java_files")
                        + " in src/defective/java" : ""));
            }
        } catch (IOException e) {
            throw new MojoExecutionException("Cannot scan sources", e);
        }
        report.put("reactor", modules);

        // 3. Candidate tests compatible with the engine -------------------------------------------------------
        List<OracleScanner.TestFile> files;
        try {
            files = OracleScanner.scanTree(oraclesDirectory.toPath());
        } catch (IOException e) {
            throw new MojoExecutionException("Cannot scan " + oraclesDirectory, e);
        }
        if (files.isEmpty()) {
            throw new MojoFailureException("No *Test.java found under " + oraclesDirectory
                    + " (set -Dgraphoracle.oracles=<dir>)");
        }
        int sup = 0, methods = 0, asserts = 0;
        List<Map<String, Object>> fl = new ArrayList<>();
        for (OracleScanner.TestFile f : files) {
            fl.add(Map.of("file", base.relativize(f.path().toAbsolutePath()).toString().replace('\\', '/'),
                    "framework", f.framework(), "supported", f.supported(), "test_methods", f.testMethods(),
                    "assertion_calls_lexical", f.assertionCalls()));
            if (f.supported()) {
                sup++; methods += f.testMethods(); asserts += f.assertionCalls();
            } else {
                getLog().warn("    " + f.path().getFileName() + " (" + f.framework() + ") is not supported by the "
                        + "Java/JUnit 4 adapter and will be ignored");
            }
        }
        info("[3/7] Candidate tests: " + sup + "/" + files.size() + " JUnit 4 classes, " + methods
                + " @Test methods, " + asserts + " assertion call sites (lexical preview; the engine extracts "
                + "the authoritative list)");
        report.put("candidate_tests", fl);

        // 4. Existing Surefire results (from a previous 'mvn test') ------------------------------------------
        Map<String, int[]> surefire = new LinkedHashMap<>();
        List<Path> surefireXml = new ArrayList<>();
        Pattern suite = Pattern.compile("<testsuite[^>]*?tests=\"(\\d+)\"[^>]*?errors=\"(\\d+)\"[^>]*?skipped=\"(\\d+)\"[^>]*?failures=\"(\\d+)\"");
        for (MavenProject p : session.getProjects()) {
            Path dir = Path.of(p.getBuild().getDirectory(), "surefire-reports");
            int[] tot = new int[4];
            if (Files.isDirectory(dir)) {
                try (Stream<Path> s = Files.list(dir)) {
                    for (Path x : s.filter(f -> f.getFileName().toString().startsWith("TEST-")
                            && f.getFileName().toString().endsWith(".xml")).sorted().toList()) {
                        surefireXml.add(x);
                        Matcher m = suite.matcher(Files.readString(x, StandardCharsets.UTF_8));
                        if (m.find()) {
                            tot[0] += Integer.parseInt(m.group(1)); tot[1] += Integer.parseInt(m.group(4));
                            tot[2] += Integer.parseInt(m.group(2)); tot[3] += Integer.parseInt(m.group(3));
                        }
                    }
                } catch (IOException e) {
                    getLog().warn("Cannot read " + dir + ": " + e.getMessage());
                }
                surefire.put(p.getArtifactId(), tot);
                info("[4/7] Surefire results of " + p.getArtifactId() + ": tests=" + tot[0] + " failures=" + tot[1]
                        + " errors=" + tot[2] + " skipped=" + tot[3]);
            }
        }
        if (surefire.isEmpty()) {
            info("[4/7] No Surefire report found (run 'mvn test' first to include the regression-test results)");
        }

        // 5. Engine run -----------------------------------------------------------------------------------------
        String id = runId != null && !runId.isBlank() ? runId
                : DateTimeFormatter.ofPattern("yyyyMMdd'T'HHmmss'Z'", Locale.ROOT).withZone(ZoneOffset.UTC).format(Instant.now()) + "-maven";
        Path parent = reportsDirectory.toPath().toAbsolutePath().normalize();
        if (!parent.startsWith(base)) {
            throw new MojoFailureException("graphoracle.reports must be inside the project directory " + base);
        }
        Path run = parent.resolve(id);
        if (Files.exists(run)) {
            throw new MojoFailureException("Run directory already exists, refusing to overwrite: " + run);
        }
        String rel = base.relativize(run).toString().replace('\\', '/');
        List<String> cmd = new ArrayList<>();
        if (mode.equals("docker")) {
            cmd.addAll(List.of(dockerExecutable, "compose", "-f", composeFile.getAbsolutePath(), "run", "--rm",
                    "-e", "GO_RUN_MODE=maven", service, "python", "graphoracle-bridge/run_analysis.py",
                    "--mode", "maven", "--run-id", id, "--out", rel, "--variants", variants));
        } else {
            if (System.getProperty("os.name").toLowerCase(Locale.ROOT).contains("win")) {
                getLog().warn("mode=local relies on POSIX process limits of the GraphOracle-AI execution layer; "
                        + "on Windows use mode=docker (default)");
            }
            cmd.addAll(List.of(python, "graphoracle-bridge/run_analysis.py", "--mode", "maven", "--run-id", id,
                    "--out", rel, "--variants", variants));
        }
        info("[5/7] Engine: " + String.join(" ", cmd));
        long te = System.currentTimeMillis();
        int rc;
        List<String> console = new ArrayList<>();
        try {
            ProcessBuilder pb = new ProcessBuilder(cmd).directory(base.toFile()).redirectErrorStream(true);
            if (mode.equals("local") && graphoracleHome != null) {
                pb.environment().put("GRAPHORACLE_HOME", graphoracleHome.getAbsolutePath());
            }
            Process proc = pb.start();
            try (BufferedReader r = new BufferedReader(new InputStreamReader(proc.getInputStream(), StandardCharsets.UTF_8))) {
                String line;
                while ((line = r.readLine()) != null) {
                    console.add(line);
                    getLog().info("  | " + line);
                }
            }
            rc = proc.waitFor();
        } catch (IOException e) {
            throw new MojoExecutionException("Cannot start the GraphOracle-AI engine (" + cmd.get(0)
                    + "). For mode=docker install Docker Desktop and build the image once: "
                    + "docker compose --profile tools build graphoracle", e);
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
            throw new MojoExecutionException("Interrupted", e);
        }
        double engineSeconds = (System.currentTimeMillis() - te) / 1000.0;
        report.put("engine_command", cmd);
        report.put("engine_exit_code", rc);
        report.put("engine_seconds", engineSeconds);

        // 6. Collect results ------------------------------------------------------------------------------------
        try {
            Files.createDirectories(run.resolve("maven"));
            Files.write(run.resolve("maven/maven_console.log"), console, StandardCharsets.UTF_8);
            if (!surefireXml.isEmpty()) {
                Path sd = Files.createDirectories(run.resolve("maven/surefire"));
                for (Path x : surefireXml) {
                    Files.copy(x, sd.resolve(x.getFileName()), StandardCopyOption.REPLACE_EXISTING);
                }
            }
        } catch (IOException e) {
            throw new MojoExecutionException("Cannot write to " + run, e);
        }
        Map<String, Object> sf = new LinkedHashMap<>();
        surefire.forEach((k, v) -> sf.put(k, Map.of("tests", v[0], "failures", v[1], "errors", v[2], "skipped", v[3])));
        report.put("surefire", sf);
        if (rc != 0) {
            writeReport(run, report, t0);
            throw new MojoFailureException("GraphOracle-AI engine failed with exit code " + rc + " (2 = frozen model "
                    + "integrity failure, 3 = stage failure). See " + run.resolve("execution.log"));
        }
        String manifest;
        try {
            manifest = Files.readString(run.resolve("run_manifest.json"), StandardCharsets.UTF_8);
        } catch (IOException e) {
            throw new MojoExecutionException("Engine finished but run_manifest.json is missing in " + run, e);
        }
        String sha = field(manifest, "sha256"), expected = field(manifest, "expected_sha256");
        if (sha == null || !sha.equals(expected)) {
            throw new MojoFailureException("Frozen model checksum not confirmed by the engine: " + sha + " vs " + expected);
        }
        info("[6/7] Frozen SEV confirmed by the engine: sha256 " + sha);
        for (String v : variants.split(",")) {
            Matcher m = Pattern.compile("\"" + v.trim() + "\":\\s*\\{\\s*\"assertions\":\\s*(\\d+),\\s*\"excluded\":\\s*(\\d+),\\s*\"actions\":\\s*(\\{[^}]*\\})")
                    .matcher(manifest);
            if (m.find()) {
                info("      " + v.trim() + " under test: " + m.group(1) + " assertions scored, " + m.group(2)
                        + " excluded, actions " + m.group(3).replaceAll("\\s+", " "));
            }
        }
        // 7. Reports -------------------------------------------------------------------------------------------
        writeReport(run, report, t0);
        info("[7/7] Reports: " + run);
        for (String f : List.of("assertions.csv", "predictions.csv", "decisions.json", "execution_metrics.json",
                "verification_report.html", "execution.log", "run_manifest.json", "SHA256SUMS.txt")) {
            info("      " + (Files.exists(run.resolve(f)) ? "[ok] " : "[missing] ") + f);
        }
        info("      cfg/ and soeg/ graphs, graphoracle_viewer_<variant>.html, maven/maven_plugin_report.json");
        info("Recorded inference results of the frozen GraphOracle-AI SEV - independent educational demonstration.");
    }

    private void writeReport(Path run, Map<String, Object> report, long t0) throws MojoExecutionException {
        report.put("total_seconds", (System.currentTimeMillis() - t0) / 1000.0);
        report.put("finished_utc", Instant.now().toString());
        try (Writer w = Files.newBufferedWriter(run.resolve("maven/maven_plugin_report.json"), StandardCharsets.UTF_8)) {
            w.write(Json.write(report));
        } catch (IOException e) {
            throw new MojoExecutionException("Cannot write plugin report", e);
        }
    }

    private static String field(String json, String key) {
        Matcher m = Pattern.compile("\"" + key + "\":\\s*\"([0-9a-f]{64})\"").matcher(json);
        return m.find() ? m.group(1) : null;
    }

    private void info(String s) {
        getLog().info(s);
    }
}
