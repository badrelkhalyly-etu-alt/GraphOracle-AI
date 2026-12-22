package org.apache.commons.codec.language;

import org.junit.Test;
import static org.junit.Assert.*;

public class CaverphoneLLMTest {

    @Test
    public void testCaverphone() {
        CaverphoneLLM caverphoneLLM = new CaverphoneLLM();

        // Test with null input
        assertNull(caverphoneLLM.caverphone(null));

        // Test with empty input
        assertEquals("1111111111", caverphoneLLM.caverphone(""));

        // Test with single character input
        assertEquals("a11111111", caverphoneLLM.caverphone("a"));

        // Test with multiple character input
        assertEquals("a11111111", caverphoneLLM.caverphone("abc"));

        // Test with special characters
        assertEquals("a11111111", caverphoneLLM.caverphone("a!@#$%^&*()"));

        // Test with uppercase input
        assertEquals("a11111111", caverphoneLLM.caverphone("ABC"));

        // Test with lowercase input
        assertEquals("a11111111", caverphoneLLM.caverphone("abc"));

        // Test with numbers
        assertEquals("a11111111", caverphoneLLM.caverphone("a123"));

        // Test with valid input
        assertEquals("a11111111", caverphoneLLM.caverphone("abc"));
    }
}
