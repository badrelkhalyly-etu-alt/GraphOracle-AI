package com.smartbank.tools.graphoracle;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import java.util.stream.Stream;

/**
 * Static pre-scan of candidate test classes, used only to report what will be analysed.
 * The authoritative assertion extraction is performed by the GraphOracle-AI analyzer (goanalyzer.instrument)
 * inside the engine run; these counts are a lexical preview and may differ (e.g. assertions on local variables).
 */
public final class OracleScanner {

    /** Result for one test source file. */
    public record TestFile(Path path, String framework, boolean supported, int testMethods, int assertionCalls) { }

    private static final Pattern TEST_ANNOTATION = Pattern.compile("@Test\\b");
    private static final Pattern ASSERT_CALL = Pattern.compile(
            "\\bassert(Equals|NotEquals|True|False|Null|NotNull|Same|NotSame|ArrayEquals|That|Throws)\\s*\\(");

    private OracleScanner() { }

    public static String framework(String src) {
        if (src.contains("org.junit.jupiter")) {
            return "JUnit 5";
        }
        if (src.contains("import org.junit.Test") || src.contains("import org.junit.*")) {
            return "JUnit 4";
        }
        return "unknown";
    }

    public static TestFile scan(Path file) throws IOException {
        String src = Files.readString(file, StandardCharsets.UTF_8);
        String fw = framework(src);
        return new TestFile(file, fw, "JUnit 4".equals(fw), count(TEST_ANNOTATION, src), count(ASSERT_CALL, src));
    }

    public static List<TestFile> scanTree(Path root) throws IOException {
        List<TestFile> out = new ArrayList<>();
        if (!Files.isDirectory(root)) {
            return out;
        }
        try (Stream<Path> s = Files.walk(root)) {
            for (Path p : s.filter(f -> f.getFileName().toString().endsWith("Test.java")).sorted().toList()) {
                out.add(scan(p));
            }
        }
        return out;
    }

    public static long countJavaFiles(Path root) throws IOException {
        if (!Files.isDirectory(root)) {
            return 0;
        }
        try (Stream<Path> s = Files.walk(root)) {
            return s.filter(f -> f.getFileName().toString().endsWith(".java")).count();
        }
    }

    private static int count(Pattern p, String s) {
        Matcher m = p.matcher(s);
        int n = 0;
        while (m.find()) {
            n++;
        }
        return n;
    }
}
