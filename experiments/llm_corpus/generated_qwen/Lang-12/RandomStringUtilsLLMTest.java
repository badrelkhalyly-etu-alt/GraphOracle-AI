package org.apache.commons.lang3;

import java.util.Random;
import junit.framework.TestCase;

public class RandomStringUtilsLLMTest extends TestCase {

    private static final String LOWERCASE_LETTERS = "abcdefghijklmnopqrstuvwxyz";
    private static final String UPPERCASE_LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ";
    private static final String DIGITS = "0123456789";
    private static final String MIXED_CHARS = LOWERCASE_LETTERS + UPPERCASE_LETTERS + DIGITS;
    private static final Random RANDOM = new Random();

    public void testRandomWithDefaultParameters() {
        String result = RandomStringUtils.random(10, 0, 0, true, true, null, RANDOM);
        assertTrue(result.length() == 10);
        assertTrue(result.matches("[a-zA-Z0-9]+"));
    }

    public void testRandomWithCustomRangeAndLettersOnly() {
        String result = RandomStringUtils.random(5, 65, 90, true, false, null, RANDOM);
        assertTrue(result.length() == 5);
        assertTrue(result.matches("[A-Z]+"));
    }

    public void testRandomWithCustomRangeAndNumbersOnly() {
        String result = RandomStringUtils.random(5, 48, 57, false, true, null, RANDOM);
        assertTrue(result.length() == 5);
        assertTrue(result.matches("[0-9]+"));
    }

    public void testRandomWithCustomSetOfChars() {
        String result = RandomStringUtils.random(7, 0, 0, false, false, MIXED_CHARS.toCharArray(), RANDOM);
        assertTrue(result.length() == 7);
        assertTrue(result.matches("[a-zA-Z0-9]+"));
    }

    public void testRandomWithNegativeCountThrowsException() {
        try {
            RandomStringUtils.random(-1, 0, 0, true, true, null, RANDOM);
            fail("Expected IllegalArgumentException");
        } catch (IllegalArgumentException e) {
            assertEquals("Requested random string length -1 is less than 0.", e.getMessage());
        }
    }

    public void testRandomWithEmptyCharSetThrowsException() {
        try {
            RandomStringUtils.random(5, 0, 0, true, true, new char[0], RANDOM);
            fail("Expected IllegalArgumentException");
        } catch (IllegalArgumentException e) {
            assertEquals("Provided chars array is empty.", e.getMessage());
        }
    }

    public void testRandomWithSurrogateCharacters() {
        String result = RandomStringUtils.random(2, 55296, 57343, true, true, null, RANDOM);
        assertTrue(result.length() == 2);
        assertTrue(Character.isHighSurrogate(result.charAt(0)) && Character.isLowSurrogate(result.charAt(1)));
    }
}
