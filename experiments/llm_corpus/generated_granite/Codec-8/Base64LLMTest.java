package org.apache.commons.codec.binary;

import org.junit.Test;
import static org.junit.Assert.*;

public class Base64LLMTest {

    @Test
    public void testSetInitialBuffer() {
        byte[] out = new byte[10];
        int outPos = 2;
        int outAvail = 8;

        Base64 base64 = new Base64();
        base64.setInitialBuffer(out, outPos, outAvail);

        assertEquals(out, base64.buffer);
        assertEquals(outPos, base64.pos);
        assertEquals(outPos, base64.readPos);
    }

    @Test
    public void testSetInitialBufferWithNullArray() {
        byte[] out = null;
        int outPos = 2;
        int outAvail = 8;

        Base64 base64 = new Base64();
        base64.setInitialBuffer(out, outPos, outAvail);

        assertEquals(out, base64.buffer);
        assertEquals(outPos, base64.pos);
        assertEquals(outPos, base64.readPos);
    }

    @Test
    public void testSetInitialBufferWithArrayLengthEqualToAvail() {
        byte[] out = new byte[8];
        int outPos = 2;
        int outAvail = 8;

        Base64 base64 = new Base64();
        base64.setInitialBuffer(out, outPos, outAvail);

        assertEquals(out, base64.buffer);
        assertEquals(outPos, base64.pos);
        assertEquals(outPos, base64.readPos);
    }
}
