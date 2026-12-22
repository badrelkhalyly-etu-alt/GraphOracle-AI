package org.apache.commons.codec.binary;

import static org.junit.Assert.assertEquals;

import org.junit.Test;

public class Base64LLMTest {

    @Test
    public void testEncode() {
        byte[] input = { 1, 2, 3 };
        byte[] expected = { 'A', 'Q', 'I', '=' };
        Base64 base64 = new Base64();
        byte[] output = base64.encode(input);
        assertEquals(expected, output);
    }
}
