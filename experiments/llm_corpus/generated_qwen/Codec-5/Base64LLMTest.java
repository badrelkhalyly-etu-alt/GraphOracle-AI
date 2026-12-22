package org.apache.commons.codec.binary;

import static org.junit.Assert.*;
import org.junit.Before;
import org.junit.Test;

public class Base64LLMTest {

    private Base64 base64;
    private byte[] buffer;
    private int pos;
    private boolean eof;
    private int modulus;
    private long x;

    @Before
    public void setUp() {
        base64 = new Base64();
        buffer = new byte[1024];
        pos = 0;
        eof = false;
        modulus = 0;
        x = 0;
    }

    @Test
    public void testDecodeWithValidData() {
        byte[] input = "SGVsbG8gV29ybGQh".getBytes(); // "Hello World!" encoded in Base64
        base64.decode(input, 0, input.length);
        assertEquals("Hello World!", new String(buffer, 0, pos));
    }

    @Test
    public void testDecodeWithPadding() {
        byte[] input = "SGVsbG8gV29ybGQ=".getBytes(); // "Hello World" encoded in Base64 with padding
        base64.decode(input, 0, input.length);
        assertEquals("Hello World", new String(buffer, 0, pos));
    }

    @Test
    public void testDecodeWithNonBase64Characters() {
        byte[] input = "SGVsbG8gV29ybGQ!@#".getBytes(); // "Hello World!@#" encoded in Base64 with non-base64 characters
        base64.decode(input, 0, input.length);
        assertEquals("Hello World", new String(buffer, 0, pos));
    }

    @Test
    public void testDecodeWithEOF() {
        byte[] input = "SGVsbG8gV29ybGQ!".getBytes(); // "Hello World!" encoded in Base64
        base64.decode(input, 0, input.length - 1); // Decode without the last character
        assertTrue(eof);
    }

    @Test
    public void testDecodeWithMultipleCalls() {
        byte[] input = "SGVsbG8gV29ybGQ!".getBytes(); // "Hello World!" encoded in Base64
        base64.decode(input, 0, input.length / 2); // First half
        base64.decode(input, input.length / 2, input.length - input.length / 2); // Second half
        assertEquals("Hello World!", new String(buffer, 0, pos));
    }

    @Test
    public void testDecodeWithEmptyInput() {
        byte[] input = "".getBytes();
        base64.decode(input, 0, input.length);
        assertEquals(0, pos);
    }

    @Test
    public void testDecodeWithSingleCharacter() {
        byte[] input = "S".getBytes(); // "S" encoded in Base64
        base64.decode(input, 0, input.length);
        assertEquals("S", new String(buffer, 0, pos));
    }

    @Test
    public void testDecodeWithAllPadding() {
        byte[] input = "===".getBytes(); // Padding only
        base64.decode(input, 0, input.length);
        assertEquals("", new String(buffer, 0, pos));
    }
}
