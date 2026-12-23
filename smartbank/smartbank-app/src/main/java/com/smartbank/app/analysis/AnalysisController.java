package com.smartbank.app.analysis;

import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.stereotype.Controller;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.ResponseBody;

import java.io.IOException;
import java.util.List;
import java.util.Map;

/**
 * "GraphOracle-AI Analysis" pages and their read-only JSON endpoints. Every probability, decision and graph shown
 * comes from files written by the GraphOracle-AI engine (go_bridge.py / run_analysis.py); nothing is computed here.
 */
@Controller
public class AnalysisController {

    private final AnalysisFiles files;
    private final AnalysisJobs jobs;

    private final String profile;

    public AnalysisController(AnalysisFiles files, AnalysisJobs jobs,
                              @org.springframework.beans.factory.annotation.Value("${spring.profiles.active:correct}") String profile) {
        this.files = files;
        this.jobs = jobs;
        this.profile = profile;
    }

    @org.springframework.web.bind.annotation.ModelAttribute("profile")
    String profile() {
        return profile;
    }

    @GetMapping("/analysis")
    String analysis() {
        return "analysis";
    }

    @GetMapping("/analysis/workflow")
    String workflow() {
        return "workflow";
    }

    @GetMapping("/api/analysis/runs") @ResponseBody
    List<Map<String, Object>> runs() throws IOException {
        return files.runs();
    }

    @GetMapping("/api/analysis/run-file") @ResponseBody
    Object runFile(@RequestParam String base, @RequestParam String name) throws IOException {
        if (!name.matches("[A-Za-z0-9_.-]+\\.json")) {
            throw new IllegalArgumentException("json files only");
        }
        return files.readJson(base, name);
    }

    @GetMapping("/api/analysis/run-dir") @ResponseBody
    List<String> runDir(@RequestParam String base, @RequestParam String sub) throws IOException {
        if (!sub.matches("cfg|soeg|maven")) {
            throw new IllegalArgumentException("cfg, soeg or maven");
        }
        return files.listDir(base, sub);
    }

    @GetMapping("/api/analysis/source") @ResponseBody
    Map<String, String> source(@RequestParam String variant, @RequestParam String file) throws IOException {
        return Map.of("variant", variant, "file", file, "source", files.source(variant, file));
    }

    @GetMapping("/api/analysis/tests") @ResponseBody
    List<Map<String, Object>> tests() throws IOException {
        return files.candidateTests();
    }

    @GetMapping("/api/analysis/jobs/current") @ResponseBody
    Map<String, Object> job() {
        return jobs.current();
    }

    @PostMapping("/api/analysis/jobs/junit") @ResponseBody
    Map<String, Object> junit(@RequestParam String variant) {
        return jobs.start(AnalysisJobs.Type.JUNIT, variant);
    }

    @PostMapping("/api/analysis/jobs/graphoracle") @ResponseBody
    Map<String, Object> graphoracle() {
        return jobs.start(AnalysisJobs.Type.GRAPHORACLE, "");
    }

    @ExceptionHandler({IllegalArgumentException.class, IllegalStateException.class})
    ResponseEntity<Map<String, String>> bad(RuntimeException e) {
        return ResponseEntity.status(HttpStatus.BAD_REQUEST).body(Map.of("error", e.getMessage()));
    }
}
