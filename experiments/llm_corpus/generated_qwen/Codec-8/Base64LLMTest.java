package org.apache.commons.codec.binary;

import static org.junit.Assert.*;
import org.junit.Before;
import org.junit.Test;

public class Base64LLMTest {

    private Base64 base64;

    @Before
    public void setUp() {
        base64 = new Base64();
    }

    @Test
    public void testSetInitialBufferWithValidParameters() {
        byte[] out = new byte[10];
        int outPos = 2;
        int outAvail = 10;

        base64.setInitialBuffer(out, outPos, outAvail);

        assertEquals("Buffer should be set to provided array", out, base64.buffer);
        assertEquals("Position should be set to provided value", outPos, base64.pos);
        assertEquals("Read position should be set to provided value", outPos, base64.readPos);
    }

    @Test
    public void testSetInitialBufferWithNullArray() {
        byte[] out = null;
        int outPos = 2;
        int outAvail = 10;

        base64.setInitialBuffer(out, outPos, outAvail);

        assertNull("Buffer should remain null when provided array is null", base64.buffer);
        assertEquals("Position should be set to provided value even when array is null", outPos, base64.pos);
        assertEquals("Read position should be set to provided value even when array is null", outPos, base64.readPos);
    }

    @Test
    public void testSetInitialBufferWithNonMatchingArraySize() {
        byte[] out = new byte[5];
        int outPos = 2;
        int outAvail = 10;

        base64.setInitialBuffer(out, outPos, outAvail);

        assertNotSame("Buffer should not be set to provided array when sizes do not match", out, base64.buffer);
        assertEquals("Position should be set to provided value even when array size does not match", outPos, base64.pos);
        assertEquals("Read position should be set to provided value even when array size does not match", outPos, base64.readPos);
    }
}
