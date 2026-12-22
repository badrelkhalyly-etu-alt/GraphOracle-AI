package org.apache.commons.codec.binary;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertTrue;

import org.junit.Test;

public class Base64LLMTest {

    @Test
    public void testDecode() {
        byte[] in = "abcd".getBytes();
        byte[] out = new byte[4];
        Base64.decode(in, 0, 4, out, 0);
        assertEquals(0, out[0]);
        assertEquals(0, out[1]);
        assertEquals(0, out[2]);
        assertEquals(0, out[3]);
    }

    @Test
    public void testDecode2() {
        byte[] in = "abcd=".getBytes();
        byte[] out = new byte[4];
        Base64.decode(in, 0, 5, out, 0);
        assertEquals(0, out[0]);
        assertEquals(0, out[1]);
        assertEquals(0, out[2]);
        assertEquals(0, out[3]);
    }

    @Test
    public void testDecode3() {
        byte[] in = "abcd==".getBytes();
        byte[] out = new byte[3];
        Base64.decode(in, 0, 6, out, 0);
        assertEquals(0, out[0]);
        assertEquals(0, out[1]);
        assertEquals(0, out[2]);
    }

    @Test
    public void testDecode4() {
        byte[] in = "abcd===".getBytes();
        byte[] out = new byte[2];
        Base64.decode(in, 0, 7, out, 0);
        assertEquals(0, out[0]);
        assertEquals(0, out[1]);
    }

    @Test
    public void testDecode5() {
        byte[] in = "abcd=====".getBytes();
        byte[] out = new byte[1];
        Base64.decode(in, 0, 8, out, 0);
        assertEquals(0, out[0]);
    }

    @Test
    public void testDecode6() {
        byte[] in = "abcd".getBytes();
        byte[] out = new byte[4];
        Base64.decode(in, 0, 4, out, 0);
        assertEquals(0, out[0]);
        assertEquals(0, out[1]);
        assertEquals(0, out[2]);
        assertEquals(0, out[3]);
    }

    @Test
    public void testDecode7() {
        byte[] in = "abcd=".getBytes();
        byte[] out = new byte[4];
        Base64.decode(in, 0, 5, out, 0);
        assertEquals(0, out[0]);
        assertEquals(0, out[1]);
        assertEquals(0, out[2]);
        assertEquals(0, out[3]);
    }

    @Test
    public void testDecode8() {
        byte[] in = "abcd==".getBytes();
        byte[] out = new byte[3];
        Base64.decode(in, 0, 6, out, 0);
        assertEquals(0, out[0]);
        assertEquals(0, out[1]);
        assertEquals(0, out[2]);
    }

    @Test
    public void testDecode9() {
        byte[] in = "abcd===".getBytes();
        byte[] out = new byte[2];
        Base64.decode(in, 0, 7, out, 0);
        assertEquals(0, out[0]);
        assertEquals(0, out[1]);
    }

    @Test
    public void testDecode10() {
        byte[] in = "abcd=====".getBytes();
        byte[] out = new byte[1];
        Base64.decode(in, 0, 8, out, 0);
        assertEquals(0, out[0]);
    }
}
