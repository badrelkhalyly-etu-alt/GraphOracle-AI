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

        // Test with known input
        assertEquals("cou2f", caverphoneLLM.caverphone("cough"));
        assertEquals("rou2f", caverphoneLLM.caverphone("rough"));
        assertEquals("tou2f", caverphoneLLM.caverphone("tough"));
        assertEquals("enou2f", caverphoneLLM.caverphone("enough"));
        assertEquals("trou2f", caverphoneLLM.caverphone("trough"));
        assertEquals("2n", caverphoneLLM.caverphone("mb"));

        // Test with known output length
        assertEquals(10, caverphoneLLM.caverphone("abc").length());
    }
}
