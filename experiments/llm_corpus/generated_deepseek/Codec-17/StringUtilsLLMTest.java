package org.apache.commons.codec.binary;

import org.junit.Test;
import static org.junit.Assert.*;

public class StringUtilsLLMTest {

    @Test
    public void testNewStringIso8859_1() {
        // Test with null input
        assertNull(StringUtils.newStringIso8859_1(null));

        // Test with valid input
        byte[] bytes = {97, 98, 99}; // 'a', 'b', 'c' in ISO-8859-1
        assertEquals("abc", StringUtils.newStringIso8859_1(bytes));

        // Test with empty input
        byte[] emptyBytes = {};
        assertEquals("", StringUtils.newStringIso8859_1(emptyBytes));
    }
}
