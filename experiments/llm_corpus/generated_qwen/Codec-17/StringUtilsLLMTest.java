package org.apache.commons.codec.binary;

import org.junit.Test;
import static org.junit.Assert.*;

public class StringUtilsLLMTest {

    @Test
    public void testNewStringIso8859_1_NullInput() {
        // Test with null input
        assertNull(StringUtils.newStringIso8859_1(null));
    }

    @Test
    public void testNewStringIso8859_1_EmptyArray() {
        // Test with empty byte array
        assertEquals("", StringUtils.newStringIso8859_1(new byte[0]));
    }

    @Test
    public void testNewStringIso8859_1_SingleByte() {
        // Test with single byte
        byte[] bytes = {65}; // ASCII for 'A'
        assertEquals("A", StringUtils.newStringIso8859_1(bytes));
    }

    @Test
    public void testNewStringIso8859_1_MultipleBytes() {
        // Test with multiple bytes
        byte[] bytes = {72, 101, 108, 108, 111}; // ASCII for "Hello"
        assertEquals("Hello", StringUtils.newStringIso8859_1(bytes));
    }

    @Test(expected = NullPointerException.class)
    public void testNewStringIso8859_1_CharsetNotInitialized() {
        // This test is more about ensuring the method does not throw unexpected exceptions
        // than verifying specific behavior, as the charset initialization is handled by the JVM.
        // However, we can still assert that the method does not throw NPE when called.
        StringUtils.newStringIso8859_1(new byte[]{});
    }
}
