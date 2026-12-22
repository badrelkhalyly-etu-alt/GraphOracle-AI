package org.apache.commons.codec.binary;

import org.junit.Test;
import org.junit.Assert;
import java.io.ByteArrayInputStream;
import java.io.IOException;

public class Base64InputStreamLLMTest {

    @Test
    public void testReadWithNullByteArray() {
        Base64InputStream inputStream = new Base64InputStream(new ByteArrayInputStream(new byte[0]));
        try {
            inputStream.read(null, 0, 0);
            Assert.fail("Expected NullPointerException");
        } catch (IOException e) {
            Assert.assertTrue(e instanceof NullPointerException);
        }
    }

    @Test
    public void testReadWithNegativeOffset() {
        Base64InputStream inputStream = new Base64InputStream(new ByteArrayInputStream(new byte[0]));
        try {
            inputStream.read(new byte[0], -1, 0);
            Assert.fail("Expected IndexOutOfBoundsException");
        } catch (IOException e) {
            Assert.assertTrue(e instanceof IndexOutOfBoundsException);
        }
    }

    @Test
    public void testReadWithNegativeLength() {
        Base64InputStream inputStream = new Base64InputStream(new ByteArrayInputStream(new byte[0]));
        try {
            inputStream.read(new byte[0], 0, -1);
            Assert.fail("Expected IndexOutOfBoundsException");
        } catch (IOException e) {
            Assert.assertTrue(e instanceof IndexOutOfBoundsException);
        }
    }

    @Test
    public void testReadWithZeroLength() {
        Base64InputStream inputStream = new Base64InputStream(new ByteArrayInputStream(new byte[0]));
        try {
            int result = inputStream.read(new byte[0], 0, 0);
            Assert.assertEquals(0, result);
        } catch (IOException e) {
            Assert.fail("Unexpected IOException: " + e.getMessage());
        }
    }

    @Test
    public void testReadWithValidParameters() {
        byte[] input = "SGVsbG8gd29ybGQ=".getBytes(); // "Hello world" in base64
        byte[] output = new byte[12];
        Base64InputStream inputStream = new Base64InputStream(new ByteArrayInputStream(input));
        try {
            int result = inputStream.read(output, 0, output.length);
            Assert.assertEquals(12, result);
            Assert.assertEquals("Hello world", new String(output));
        } catch (IOException e) {
            Assert.fail("Unexpected IOException: " + e.getMessage());
        }
    }
}
