package org.apache.commons.codec.binary;

import org.junit.Test;
import static org.junit.Assert.*;

public class Base64LLMTest {

    @Test
    public void testBase64() {
        Base64 base64 = new Base64();
        assertEquals(false, base64.isUrlSafe());
        assertEquals(0, base64.getLineWidth());
        assertEquals(Base64.STANDARD_ENCODE_TABLE, base64.getEncodingTable());
        assertTrue(base64.isDecodeSupported());
        assertTrue(base64.isEncodeSupported());
    }
}
