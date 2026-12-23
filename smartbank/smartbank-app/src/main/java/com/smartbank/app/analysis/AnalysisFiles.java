package com.smartbank.app.analysis;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.stream.Stream;

/** Read-only access to the SmartBank sources, candidate tests and GraphOracle-AI run directories. */
@Component
public class AnalysisFiles {

    private final Path root;
    private final ObjectMapper json = new ObjectMapper();

    public AnalysisFiles(@Value("${smartbank.root:}") String configured) {
        Path p = configured.isBlank() ? Path.of(System.getProperty("user.dir")) : Path.of(configured);
        p = p.toAbsolutePath().normalize();
        if (!Files.exists(p.resolve("graphoracle-oracles")) && Files.exists(p.getParent().resolve("graphoracle-oracles"))) {
            p = p.getParent();
        }
        this.root = p;
    }

    public Path root() {
        return root;
    }

    /** Resolves a relative path inside an allowed base directory; refuses traversal. */
    public Path inside(Path base, String rel) {
        Path b = base.toAbsolutePath().normalize();
        Path r = b.resolve(rel).normalize();
        if (!r.startsWith(b)) {
            throw new IllegalArgumentException("path outside the allowed directory");
        }
        return r;
    }

    public String source(String variant, String file) throws IOException {
        String dir = "defective".equals(variant) ? "smartbank-core/src/defective/java" : "smartbank-core/src/main/java";
        if (!file.endsWith(".java")) {
            throw new IllegalArgumentException("only .java files");
        }
        return Files.readString(inside(root.resolve(dir), file), StandardCharsets.UTF_8);
    }

    public List<Map<String, Object>> candidateTests() throws IOException {
        Path base = root.resolve("graphoracle-oracles/src/test/java");
        List<Map<String, Object>> out = new ArrayList<>();
        try (Stream<Path> s = Files.walk(base)) {
            for (Path p : s.filter(f -> f.toString().endsWith("Test.java")).sorted().toList()) {
                Map<String, Object> m = new LinkedHashMap<>();
                m.put("file", base.relativize(p).toString().replace('\\', '/'));
                m.put("source", Files.readString(p, StandardCharsets.UTF_8));
                out.add(m);
            }
        }
        Path sc = root.resolve("graphoracle-oracles/scenarios.csv");
        if (Files.exists(sc)) {
            out.add(Map.of("file", "scenarios.csv (evaluation metadata, never given to the model)",
                    "source", Files.readString(sc, StandardCharsets.UTF_8)));
        }
        return out;
    }

    /** All run directories: reports/original (recorded package reports) and reports/{docker,maven}/<run-id>. */
    public List<Map<String, Object>> runs() throws IOException {
        List<Map<String, Object>> out = new ArrayList<>();
        Path rep = root.resolve("reports");
        Path orig = rep.resolve("original");
        if (Files.exists(orig.resolve("verification_defective.json"))) {
            out.add(run("original", "original", orig));
        }
        for (String mode : List.of("docker", "maven")) {
            Path d = rep.resolve(mode);
            if (!Files.isDirectory(d)) {
                continue;
            }
            try (Stream<Path> s = Files.list(d)) {
                for (Path p : s.filter(Files::isDirectory).toList()) {
                    if (Files.exists(p.resolve("verification_defective.json")) || Files.exists(p.resolve("verification_correct.json"))) {
                        out.add(run(mode, p.getFileName().toString(), p));
                    }
                }
            }
        }
        out.sort(Comparator.comparing((Map<String, Object> m) -> String.valueOf(m.get("generated_at"))).reversed());
        return out;
    }

    private Map<String, Object> run(String mode, String id, Path p) throws IOException {
        Map<String, Object> m = new LinkedHashMap<>();
        m.put("mode", mode);
        m.put("id", id);
        m.put("base", "/" + root.resolve("reports").relativize(p).toString().replace('\\', '/') + "/");
        Path f = Files.exists(p.resolve("verification_defective.json")) ? p.resolve("verification_defective.json") : p.resolve("verification_correct.json");
        JsonNode meta = json.readTree(f.toFile()).get("meta");
        m.put("generated_at", meta.path("generated_at").asText());
        m.put("sha256", meta.path("sha256").asText());
        Path man = p.resolve("run_manifest.json");
        if (Files.exists(man)) {
            JsonNode j = json.readTree(man.toFile());
            m.put("exit_code", j.path("exit_code").asInt());
            m.put("started_utc", j.path("started_utc").asText());
            m.put("has_manifest", true);
        } else {
            m.put("has_manifest", false);
        }
        List<String> files = new ArrayList<>();
        try (Stream<Path> s = Files.list(p)) {
            s.filter(Files::isRegularFile).map(x -> x.getFileName().toString()).sorted().forEach(files::add);
        }
        m.put("files", files);
        return m;
    }

    public JsonNode readJson(String base, String name) throws IOException {
        return json.readTree(inside(root.resolve("reports"), base.replaceFirst("^/", "") + name).toFile());
    }

    public List<String> listDir(String base, String sub) throws IOException {
        Path d = inside(root.resolve("reports"), base.replaceFirst("^/", "") + sub);
        if (!Files.isDirectory(d)) {
            return List.of();
        }
        try (Stream<Path> s = Files.list(d)) {
            return s.map(x -> x.getFileName().toString()).sorted().toList();
        }
    }
}
