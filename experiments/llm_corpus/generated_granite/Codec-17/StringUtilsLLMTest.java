package org.apache.commons.codec.binary;

import org.junit.Test;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertNull;

public class StringUtilsLLMTest {

    @Test
    public void testNewStringIso8859_1() {
        final byte[] bytes = null;
        final String result = StringUtils.newStringIso8859_1(bytes);
        assertNull(result);
    }

    @Test
    public void testNewStringIso8859_1_empty() {
        final byte[] bytes = new byte[0];
        final String result = StringUtils.newStringIso8859_1(bytes);
        assertEquals("", result);
    }

    @Test
    public void testNewStringIso8859_1_normal() {
        final byte[] bytes = "Hello, World!".getBytes(Charsets.ISO_8859_1);
        final String result = StringUtils.newStringIso8859_1(bytes);
        assertEquals("Hello, World!", result);
    }
}
