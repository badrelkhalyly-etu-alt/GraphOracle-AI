package org.apache.commons.lang3;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertTrue;

import java.util.Random;

import org.junit.Test;

public class RandomStringUtilsLLMTest {

    @Test
    public void testRandom() {
        String randomString = RandomStringUtils.random(10, 0, 0, true, true, null, new Random());
        assertEquals(10, randomString.length());
        assertTrue(randomString.matches("[a-zA-Z0-9]+"));
    }

    @Test
    public void testRandomWithCustomChars() {
        String randomString = RandomStringUtils.random(10, 0, 0, false, false, "abc".toCharArray(), new Random());
        assertEquals(10, randomString.length());
        assertTrue(randomString.matches("[abc]+"));
    }

    @Test
    public void testRandomWithStartAndEnd() {
        String randomString = RandomStringUtils.random(10, 32, 126, true, true, null, new Random());
        assertEquals(10, randomString.length());
        assertTrue(randomString.matches("[!-~]+"));
    }
}
