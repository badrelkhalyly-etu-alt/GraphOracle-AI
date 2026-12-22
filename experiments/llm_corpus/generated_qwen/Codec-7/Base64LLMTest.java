package org.apache.commons.codec.binary;

import org.junit.Test;
import static org.junit.Assert.*;

public class Base64LLMTest {

    @Test
    public void testEncodeBase64String() {
        // Test case 1: Empty byte array
        byte[] emptyArray = new byte[0];
        assertEquals("", Base64.encodeBase64String(emptyArray));

        // Test case 2: Single byte
        byte[] singleByte = { 0x41 }; // 'A'
        assertEquals("QQ==", Base64.encodeBase64String(singleByte));

        // Test case 3: Multiple bytes
        byte[] multipleBytes = { 0x41, 0x42, 0x43 }; // 'ABC'
        assertEquals("QUJD", Base64.encodeBase64String(multipleBytes));

        // Test case 4: Byte array with padding
        byte[] paddedBytes = { 0x41, 0x42 }; // 'AB'
        assertEquals("QUJCA==", Base64.encodeBase64String(paddedBytes));

        // Test case 5: Byte array longer than 76 characters per line
        byte[] longBytes = new byte[90];
        for (int i = 0; i < longBytes.length; i++) {
            longBytes[i] = (byte) ('A' + i % 26);
        }
        String encodedLongBytes = Base64.encodeBase64String(longBytes);
        assertTrue(encodedLongBytes.contains("\n"));
    }

    @Test(expected = NullPointerException.class)
    public void testEncodeBase64StringWithNullInput() {
        Base64.encodeBase64String(null);
    }
}
