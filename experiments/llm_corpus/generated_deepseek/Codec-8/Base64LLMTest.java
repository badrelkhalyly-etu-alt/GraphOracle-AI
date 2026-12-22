package org.apache.commons.codec.binary;

import org.apache.commons.codec.binary.Base64;
import org.junit.Test;
import static org.junit.Assert.*;

public class Base64LLMTest {

    @Test
    public void testSetInitialBuffer() {
        Base64 base64 = new Base64();
        byte[] out = new byte[10];
        int outPos = 5;
        int outAvail = 10;

        // Test with valid parameters
        base64.setInitialBuffer(out, outPos, outAvail);
        assertEquals(out, base64.getBuffer());
        assertEquals(outPos, base64.getPos());
        assertEquals(outPos, base64.getReadPos());

        // Test with null out parameter
        base64.setInitialBuffer(null, outPos, outAvail);
        assertNull(base64.getBuffer());

        // Test with outAvail not equal to out length
        out = new byte[5];
        outAvail = 10;
        base64.setInitialBuffer(out, outPos, outAvail);
        assertNotEquals(out, base64.getBuffer());
        assertNotEquals(outAvail, base64.getBuffer().length);
    }
}
