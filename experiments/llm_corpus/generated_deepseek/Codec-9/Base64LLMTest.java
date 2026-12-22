package org.apache.commons.codec.binary;

import org.apache.commons.codec.binary.Base64;
import org.junit.Assert;
import org.junit.Test;

public class Base64LLMTest {

    @Test
    public void testEncodeBase64_nullInput() {
        byte[] result = Base64.encodeBase64(null, false, false, 100);
        Assert.assertNull(result);
    }

    @Test
    public void testEncodeBase64_emptyInput() {
        byte[] input = new byte[0];
        byte[] result = Base64.encodeBase64(input, false, false, 100);
        Assert.assertArrayEquals(input, result);
    }

    @Test
    public void testEncodeBase64_chunked() {
        byte[] input = "Hello, World!".getBytes();
        byte[] result = Base64.encodeBase64(input, true, false, 100);
        Assert.assertNotNull(result);
        Assert.assertTrue(result.length > 0);
    }

    @Test
    public void testEncodeBase64_notChunked() {
        byte[] input = "Hello, World!".getBytes();
        byte[] result = Base64.encodeBase64(input, false, false, 100);
        Assert.assertNotNull(result);
        Assert.assertTrue(result.length > 0);
    }

    @Test(expected = IllegalArgumentException.class)
    public void testEncodeBase64_maxResultSizeExceeded() {
        byte[] input = "Hello, World!".getBytes();
        Base64.encodeBase64(input, true, false, 5);
    }
}
