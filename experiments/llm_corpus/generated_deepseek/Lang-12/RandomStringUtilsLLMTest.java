package org.apache.commons.lang3;

import org.junit.Test;
import org.junit.Assert;

import java.util.Random;

public class RandomStringUtilsLLMTest {

    @Test
    public void testRandomStringWithAllOptions() {
        Random random = new Random();
        int count = 10;
        int start = 32;
        int end = 126;
        boolean letters = true;
        boolean numbers = true;
        char[] chars = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ1234567890".toCharArray();

        String result = RandomStringUtils.random(count, start, end, letters, numbers, chars, random);

        Assert.assertEquals(count, result.length());
        for (char c : result.toCharArray()) {
            Assert.assertTrue(c >= start && c < end);
            Assert.assertTrue(Character.isLetter(c) || Character.isDigit(c));
        }
    }

    @Test
    public void testRandomStringWithLettersOnly() {
        Random random = new Random();
        int count = 10;
        int start = 65;
        int end = 91;
        boolean letters = true;
        boolean numbers = false;
        char[] chars = "ABCDEFGHIJKLMNOPQRSTUVWXYZ".toCharArray();

        String result = RandomStringUtils.random(count, start, end, letters, numbers, chars, random);

        Assert.assertEquals(count, result.length());
        for (char c : result.toCharArray()) {
            Assert.assertTrue(c >= start && c < end);
            Assert.assertTrue(Character.isLetter(c));
        }
    }

    @Test
    public void testRandomStringWithNumbersOnly() {
        Random random = new Random();
        int count = 10;
        int start = 48;
        int end = 58;
        boolean letters = false;
        boolean numbers = true;
        char[] chars = "1234567890".toCharArray();

        String result = RandomStringUtils.random(count, start, end, letters, numbers, chars, random);

        Assert.assertEquals(count, result.length());
        for (char c : result.toCharArray()) {
            Assert.assertTrue(c >= start && c < end);
            Assert.assertTrue(Character.isDigit(c));
        }
    }

    @Test
    public void testRandomStringWithNoLettersOrNumbers() {
        Random random = new Random();
        int count = 10;
        int start = 0;
        int end = 128;
        boolean letters = false;
        boolean numbers = false;
        char[] chars = null;

        String result = RandomStringUtils.random(count, start, end, letters, numbers, chars, random);

        Assert.assertEquals(count, result.length());
        for (char c : result.toCharArray()) {
            Assert.assertTrue(c >= start && c < end);
        }
    }
}
