package org.apache.commons.lang3;

import org.junit.Test;
import static org.junit.Assert.*;

public class SystemUtilsLLMTest {

    @Test
    public void testToJavaVersionInt() {
        // Test with valid Java version strings
        assertEquals(120, SystemUtils.toJavaVersionInt("1.2"));
        assertEquals(131, SystemUtils.toJavaVersionInt("1.3.1"));
        assertEquals(160, SystemUtils.toJavaVersionInt("1.6.0_20"));

        // Test with invalid Java version strings
        try {
            SystemUtils.toJavaVersionInt("invalid");
            fail("Expected IllegalArgumentException for invalid version string");
        } catch (IllegalArgumentException e) {
            assertTrue(e.getMessage().contains("Invalid version string"));
        }

        // Test with null input
        try {
            SystemUtils.toJavaVersionInt(null);
            fail("Expected NullPointerException for null input");
        } catch (NullPointerException e) {
            // Expected exception
        }

        // Test with empty string input
        try {
            SystemUtils.toJavaVersionInt("");
            fail("Expected IllegalArgumentException for empty string");
        } catch (IllegalArgumentException e) {
            assertTrue(e.getMessage().contains("Invalid version string"));
        }

        // Test with version string without minor version
        assertEquals(12, SystemUtils.toJavaVersionInt("1.2.0"));
    }
}
