package org.apache.commons.codec.binary;

import static org.junit.Assert.*;
import org.junit.Before;
import org.junit.Test;

public class Base64LLMTest {

    private Base64 base64;
    private byte[] input;
    private byte[] output;

    @Before
    public void setUp() {
        base64 = new Base64();
        input = new byte[0];
        output = new byte[0];
    }

    @Test
    public void testEncodeEmptyArray() {
        base64.encode(input, 0, 0);
        assertTrue("Output buffer should be empty", output.length == 0);
    }

    @Test
    public void testEncodeSingleByte() {
        input = new byte[]{65}; // 'A'
        base64.encode(input, 0, 1);
        assertEquals("Encoded single byte should be 'QQ=='", "QQ==", new String(output));
    }

    @Test
    public void testEncodeTwoBytes() {
        input = new byte[]{65, 66}; // 'AB'
        base64.encode(input, 0, 2);
        assertEquals("Encoded two bytes should be 'QUJD'", "QUJD", new String(output));
    }

    @Test
    public void testEncodeThreeBytes() {
        input = new byte[]{65, 66, 67}; // 'ABC'
        base64.encode(input, 0, 3);
        assertEquals("Encoded three bytes should be 'QUJDRA=='", "QUJDRA==", new String(output));
    }

    @Test
    public void testEncodeFourBytes() {
        input = new byte[]{65, 66, 67, 68}; // 'ABCD'
        base64.encode(input, 0, 4);
        assertEquals("Encoded four bytes should be 'QUJDREU='", "QUJDREU=", new String(output));
    }

    @Test
    public void testEncodeWithPadding() {
        input = new byte[]{65, 66, 67, 68, 69}; // 'ABCDE'
        base64.encode(input, 0, 5);
        assertEquals("Encoded five bytes should be 'QUJDREVlRQ=='", "QUJDREVlRQ==", new String(output));
    }

    @Test
    public void testEncodeWithLineLength() {
        base64.setLineLength(4);
        input = new byte[]{65, 66, 67, 68, 69}; // 'ABCDE'
        base64.encode(input, 0, 5);
        assertEquals("Encoded five bytes with line length should be 'QUJDRE\nVlRQ=='", "QUJDRE\nVlRQ==", new String(output));
    }

    @Test
    public void testEncodeWithUrlSafeEncoding() {
        base64.setUrlSafe(true);
        input = new byte[]{65}; // 'A'
        base64.encode(input, 0, 1);
        assertEquals("URL-safe encoded single byte should be 'QA=='", "QA==", new String(output));
    }

    @Test
    public void testEncodeWithEof() {
        input = new byte[]{65}; // 'A'
        base64.encode(input, 0, 1);
        base64.encode(new byte[0], 0, -1);
        assertEquals("Encoded single byte followed by EOF should be 'QA=='", "QA==", new String(output));
    }
}
