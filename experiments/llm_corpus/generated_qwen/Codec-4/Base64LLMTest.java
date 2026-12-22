package org.apache.commons.codec.binary;

import static org.junit.Assert.*;
import org.junit.Test;

public class Base64LLMTest {

    @Test
    public void testDefaultConstructor() {
        Base64 base64 = new Base64();
        
        // Check if the constructor sets the correct properties
        assertFalse("Chunking should be disabled by default", base64.isChunked());
        assertArrayEquals("Encoding table should be STANDARD_ENCODE_TABLE",
                          Base64.STANDARD_ENCODE_TABLE, base64.getEncodeTable());
    }

}
