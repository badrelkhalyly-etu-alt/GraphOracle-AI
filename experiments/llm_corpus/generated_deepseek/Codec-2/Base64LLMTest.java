package org.apache.commons.codec.binary;

import org.apache.commons.codec.binary.Base64;
import org.junit.Test;
import static org.junit.Assert.*;

public class Base64LLMTest {

    @Test
    public void testEncodeWithEOF() {
        Base64 base64 = new Base64();
        byte[] input = new byte[]{0x01, 0x02, 0x03};
        base64.encode(input, 0, -1);
        byte[] encoded = base64.getEncoderBuffer();
        byte[] expected = new byte[]{0x01, 0x02, 0x03};
        assertArrayEquals(expected, encoded);
    }

    @Test
    public void testEncodeWithNoEOF() {
        Base64 base64 = new Base64();
        byte[] input = new byte[]{0x01, 0x02, 0x03};
        base64.encode(input, 0, 3);
        byte[] encoded = base64.getEncoderBuffer();
        byte[] expected = new byte[]{0x01, 0x02, 0x03};
        assertArrayEquals(expected, encoded);
    }

    @Test
    public void testEncodeWithNullInput() {
        Base64 base64 = new Base64();
        try {
            base64.encode(null, 0, 0);
            fail("Expected IllegalArgumentException");
        } catch (IllegalArgumentException e) {
            assertEquals("Input array is null", e.getMessage());
        }
    }

    @Test
    public void testEncodeWithNegativePosition() {
        Base64 base64 = new Base64();
        byte[] input = new byte[]{0x01, 0x02, 0x03};
        try {
            base64.encode(input, -1, 3);
            fail("Expected IllegalArgumentException");
        } catch (IllegalArgumentException e) {
            assertEquals("Position is negative", e.getMessage());
        }
    }

    @Test
    public void testEncodeWithNegativeAvailability() {
        Base64 base64 = new Base64();
        byte[] input = new byte[]{0x01, 0x02, 0x03};
        try {
            base64.encode(input, 0, -4);
            fail("Expected IllegalArgumentException");
        } catch (IllegalArgumentException e) {
            assertEquals("Availability is negative", e.getMessage());
        }
    }
}
