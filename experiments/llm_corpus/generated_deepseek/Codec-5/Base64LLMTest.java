package org.apache.commons.codec.binary;

import org.apache.commons.codec.binary.Base64;
import org.junit.Test;
import static org.junit.Assert.*;

public class Base64LLMTest {

    @Test
    public void testDecode() {
        Base64 base64 = new Base64();
        byte[] in = "QmFzZTY0QmFzZTY0QmFzZTY0QmFzZTY0QmFzZTY0".getBytes();
        byte[] expected = "Base64Base64Base64Base64".getBytes();
        byte[] buffer = new byte[expected.length];
        int inPos = 0;
        int inAvail = in.length;

        // Call the decode method twice to handle both normal data and EOF
        base64.decode(in, inPos, inAvail);
        inAvail = -1;
        base64.decode(in, inPos, inAvail);

        // Check the decoded data
        assertArrayEquals(expected, buffer);
    }
}
