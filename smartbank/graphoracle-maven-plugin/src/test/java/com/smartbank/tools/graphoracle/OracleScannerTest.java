package com.smartbank.tools.graphoracle;

import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;
import java.util.Map;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

class OracleScannerTest {

    @Test
    void detectsJUnit4TestsAndAssertions(@TempDir Path dir) throws Exception {
        Files.writeString(dir.resolve("AccountServiceTest.java"), """
                import org.junit.Test;
                import static org.junit.Assert.assertEquals;
                public class AccountServiceTest {
                  @Test public void a() { assertEquals(1, 1); }
                  @Test public void b() { assertTrue(true); assertFalse(false); }
                }""");
        Files.writeString(dir.resolve("ModernTest.java"), """
                import org.junit.jupiter.api.Test;
                class ModernTest { @Test void x() { org.junit.jupiter.api.Assertions.assertEquals(1, 1); } }""");
        List<OracleScanner.TestFile> files = OracleScanner.scanTree(dir);
        assertEquals(2, files.size());
        OracleScanner.TestFile j4 = files.get(0);
        assertEquals("JUnit 4", j4.framework());
        assertTrue(j4.supported());
        assertEquals(2, j4.testMethods());
        assertEquals(3, j4.assertionCalls());
        assertFalse(files.get(1).supported());
        assertEquals("JUnit 5", files.get(1).framework());
    }

    @Test
    void jsonEscapesStrings() {
        java.util.LinkedHashMap<String, Object> m = new java.util.LinkedHashMap<>();
        m.put("a", "x\"y");
        m.put("n", 2);
        assertEquals("{\n  \"a\": \"x\\\"y\",\n  \"n\": 2\n}\n", Json.write(m));
    }
}
