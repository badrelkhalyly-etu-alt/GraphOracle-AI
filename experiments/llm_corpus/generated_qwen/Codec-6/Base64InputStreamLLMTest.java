package org.apache.commons.codec.binary;

import static org.junit.Assert.*;
import java.io.ByteArrayInputStream;
import java.io.IOException;
import org.junit.Before;
import org.junit.Test;

public class Base64InputStreamLLMTest {

    private Base64InputStream base64InputStream;
    private ByteArrayInputStream byteArrayInputStream;

    @Before
    public void setUp() {
        String inputString = "Hello, World!";
        byte[] inputBytes = inputString.getBytes();
        byteArrayInputStream = new ByteArrayInputStream(inputBytes);
        base64InputStream = new Base64InputStream(byteArrayInputStream);
    }

    @Test(expected = NullPointerException.class)
    public void testReadWithNullByteArray() throws IOException {
        base64InputStream.read((byte[]) null, 0, 1);
    }

    @Test(expected = IndexOutOfBoundsException.class)
    public void testReadWithNegativeOffset() throws IOException {
        base64InputStream.read(new byte[1], -1, 1);
    }

    @Test(expected = IndexOutOfBoundsException.class)
    public void testReadWithNegativeLength() throws IOException {
        base64InputStream.read(new byte[1], 0, -1);
    }

    @Test(expected = IndexOutOfBoundsException.class)
    public void testReadWithOffsetGreaterThanArrayLength() throws IOException {
        base64InputStream.read(new byte[1], 2, 1);
    }

    @Test(expected = IndexOutOfBoundsException.class)
    public void testReadWithOffsetAndLengthExceedingArrayLength() throws IOException {
        base64InputStream.read(new byte[1], 0, 2);
    }

    @Test
    public void testReadWithZeroLength() throws IOException {
        assertEquals(0, base64InputStream.read(new byte[1], 0, 0));
    }

    @Test
    public void testReadWithValidParameters() throws IOException {
        byte[] outputBytes = new byte[13];
        int bytesRead = base64InputStream.read(outputBytes, 0, 13);
        assertEquals(13, bytesRead);
        assertTrue("Output should match input", new String(outputBytes).equals("Hello, World!"));
    }

    @Test
    public void testReadAfterEndOfStream() throws IOException {
        byte[] outputBytes = new byte[13];
        base64InputStream.read(outputBytes, 0, 13); // Read all bytes
        assertEquals(-1, base64InputStream.read(outputBytes, 0, 1)); // Should return -1 indicating end of stream
    }
}
