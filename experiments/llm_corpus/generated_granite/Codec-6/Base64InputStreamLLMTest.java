package org.apache.commons.codec.binary;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertTrue;
import static org.junit.Assert.fail;

import java.io.ByteArrayInputStream;
import java.io.IOException;

import org.junit.Test;

public class Base64InputStreamLLMTest {

    @Test
    public void testRead() {
        byte[] input = new byte[10];
        for (int i = 0; i < 10; i++) {
            input[i] = (byte) (i % 256);
        }
        String base64String = Base64.encodeBase64String(input);
        ByteArrayInputStream bais = new ByteArrayInputStream(base64String.getBytes());
        Base64InputStream bais2 = new Base64InputStream(bais, Base64.DEFAULT);
        byte[] output = new byte[10];
        try {
            assertEquals(10, bais2.read(output));
            for (int i = 0; i < 10; i++) {
                assertEquals(input[i], output[i]);
            }
        } catch (IOException e) {
            fail(e.getMessage());
        }
    }

    @Test
    public void testReadWithOffset() {
        byte[] input = new byte[10];
        for (int i = 0; i < 10; i++) {
            input[i] = (byte) (i % 256);
        }
        String base64String = Base64.encodeBase64String(input);
        ByteArrayInputStream bais = new ByteArrayInputStream(base64String.getBytes());
        Base64InputStream bais2 = new Base64InputStream(bais, Base64.DEFAULT);
        byte[] output = new byte[20];
        try {
            assertEquals(10, bais2.read(output, 5, 10));
            for (int i = 0; i < 10; i++) {
                assertEquals(input[i], output[i + 5]);
            }
        } catch (IOException e) {
            fail(e.getMessage());
        }
    }

    @Test
    public void testReadWithOffsetAndLength() {
        byte[] input = new byte[10];
        for (int i = 0; i < 10; i++) {
            input[i] = (byte) (i % 256);
        }
        String base64String = Base64.encodeBase64String(input);
        ByteArrayInputStream bais = new ByteArrayInputStream(base64String.getBytes());
        Base64InputStream bais2 = new Base64InputStream(bais, Base64.DEFAULT);
        byte[] output = new byte[20];
        try {
            assertEquals(5, bais2.read(output, 5, 5));
            for (int i = 0; i < 5; i++) {
                assertEquals(input[i], output[i + 5]);
            }
        } catch (IOException e) {
            fail(e.getMessage());
        }
    }

    @Test
    public void testReadWithOffsetAndLength2() {
        byte[] input = new byte[10];
        for (int i = 0; i < 10; i++) {
            input[i] = (byte) (i % 256);
        }
        String base64String = Base64.encodeBase64String(input);
        ByteArrayInputStream bais = new ByteArrayInputStream(base64String.getBytes());
        Base64InputStream bais2 = new Base64InputStream(bais, Base64.DEFAULT);
        byte[] output = new byte[20];
        try {
            assertEquals(5, bais2.read(output, 5, 5));
            for (int i = 0; i < 5; i++) {
                assertEquals(input[i], output[i + 5]);
            }
        } catch (IOException e) {
            fail(e.getMessage());
        }
    }

    @Test
    public void testReadWithOffsetAndLength3() {
        byte[] input = new byte[10];
        for (int i = 0; i < 10; i++) {
            input[i] = (byte) (i % 256);
        }
        String base64String = Base64.encodeBase64String(input);
        ByteArrayInputStream bais = new ByteArrayInputStream(base64String.getBytes());
        Base64InputStream bais2 = new Base64InputStream(bais, Base64.DEFAULT);
        byte[] output = new byte[20];
        try {
            assertEquals(5, bais2.read(output, 5, 5));
            for (int i = 0; i < 5; i++) {
                assertEquals(input[i], output[i + 5]);
            }
        } catch (IOException e) {
            fail(e.getMessage());
        }
    }

    @Test
    public void testReadWithOffsetAndLength4() {
        byte[] input = new byte[10];
        for (int i = 0; i < 10; i++) {
            input[i] = (byte) (i % 256);
        }
        String base64String = Base64.encodeBase64String(input);
        ByteArrayInputStream bais = new ByteArrayInputStream(base64String.getBytes());
        Base64InputStream bais2 = new Base64InputStream(bais, Base64.DEFAULT);
        byte[] output = new byte[20];
        try {
            assertEquals(5, bais2.read(output, 5, 5));
            for (int i = 0; i < 5; i++) {
                assertEquals(input[i], output[i + 5]);
            }
        } catch (IOException e) {
            fail(e.getMessage());
        }
    }

    @Test
    public void testReadWithOffsetAndLength5() {
        byte[] input = new byte[10];
        for (int i = 0; i < 10; i++) {
            input[i] = (byte) (i % 256);
        }
        String base64String = Base64.encodeBase64String(input);
        ByteArrayInputStream bais = new ByteArrayInputStream(base64String.getBytes());
        Base64InputStream bais2 = new Base64InputStream(bais, Base64.DEFAULT);
        byte[] output = new byte[20];
        try {
            assertEquals(5, bais2.read(output, 5, 5));
            for (int i = 0; i < 5; i++) {
                assertEquals(input[i], output[i + 5]);
            }
        } catch (IOException e) {
            fail(e.getMessage());
        }
    }

    @Test
    public void testReadWithOffsetAndLength6() {
        byte[] input = new byte[10];
        for (int i = 0; i