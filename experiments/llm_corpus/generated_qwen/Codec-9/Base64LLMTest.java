package org.apache.commons.codec.binary;

import org.junit.BeforeClass;
import org.junit.Test;

import java.util.Arrays;

import static org.junit.Assert.*;

public class Base64LLMTest {

    private static final String TEST_STRING = "Hello, World!";
    private static final byte[] TEST_BYTES = TEST_STRING.getBytes();
    private static final String EXPECTED_BASE64 = "SGVsbG8sIFdvcmxkIQ==";
    private static final String EXPECTED_URL_SAFE_BASE64 = "SGVsbG8sIFdvcmxkIQ--";

    @BeforeClass
    public static void setUp() throws Exception {
        // No setup required for this test class
    }

    @Test(expected = IllegalArgumentException.class)
    public void testEncodeBase64WithMaxResultSizeTooSmall() {
        Base64.encodeBase64(TEST_BYTES, false, false, 5);
    }

    @Test
    public void testEncodeBase64WithoutChunkingAndUrlSafe() {
        byte[] encodedBytes = Base64.encodeBase64(TEST_BYTES, false, false, 100);
        assertEquals(EXPECTED_BASE64, new String(encodedBytes));
    }

    @Test
    public void testEncodeBase64WithChunkingAndUrlSafe() {
        byte[] encodedBytes = Base64.encodeBase64(TEST_BYTES, true, true, 100);
        assertEquals(EXPECTED_URL_SAFE_BASE64, new String(encodedBytes));
    }

    @Test
    public void testEncodeBase64WithEmptyArray() {
        byte[] encodedBytes = Base64.encodeBase64(new byte[0], false, false, 100);
        assertTrue(Arrays.equals(new byte[0], encodedBytes));
    }

    @Test
    public void testEncodeBase64WithNullArray() {
        byte[] encodedBytes = Base64.encodeBase64(null, false, false, 100);
        assertNull(encodedBytes);
    }
}
