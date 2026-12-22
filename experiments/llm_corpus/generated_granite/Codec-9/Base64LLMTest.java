package org.apache.commons.codec.binary;

import static org.junit.Assert.assertEquals;

import org.junit.Test;

public class Base64LLMTest {

    @Test
    public void testEncodeBase64() {
        byte[] binaryData = new byte[] { 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15 };
        byte[] expected = "AQIDBAUGBwgJCgsMDQ4PEA==".getBytes();
        Base64 b64 = new Base64(0, CHUNK_SEPARATOR, false);
        byte[] actual = b64.encode(binaryData);
        assertEquals(expected, actual);
    }
}
