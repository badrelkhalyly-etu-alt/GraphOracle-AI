package org.apache.commons.codec.binary;

import static org.junit.Assert.assertEquals;

import org.apache.commons.codec.binary.Base64;
import org.junit.Test;

public class Base64LLMTest {

    @Test
    public void testEncodeBase64String() {
        byte[] binaryData = "Hello, World!".getBytes();
        String encodedString = Base64.encodeBase64String(binaryData);
        assertEquals("SGVsbG8sIFdvcmxkIQ==", encodedString);
    }
}
