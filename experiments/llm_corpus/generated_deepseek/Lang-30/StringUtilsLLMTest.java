package org.apache.commons.lang3;

import org.junit.Test;
import static org.junit.Assert.*;

public class StringUtilsLLMTest {

    @Test
    public void testIndexOfAny_NullString() {
        int result = StringUtils.indexOfAny(null, new char[]{'a', 'b'});
        assertEquals(-1, result);
    }

    @Test
    public void testIndexOfAny_EmptyString() {
        int result = StringUtils.indexOfAny("", new char[]{'a', 'b'});
        assertEquals(-1, result);
    }

    @Test
    public void testIndexOfAny_NullSearchChars() {
        int result = StringUtils.indexOfAny("test", null);
        assertEquals(-1, result);
    }

    @Test
    public void testIndexOfAny_EmptySearchChars() {
        int result = StringUtils.indexOfAny("test", new char[]{});
        assertEquals(-1, result);
    }

    @Test
    public void testIndexOfAny_FirstIndexOfChar() {
        int result = StringUtils.indexOfAny("zzabyycdxx", new char[]{'z', 'a'});
        assertEquals(0, result);
    }

    @Test
    public void testIndexOfAny_SecondIndexOfChar() {
        int result = StringUtils.indexOfAny("zzabyycdxx", new char[]{'b', 'y'});
        assertEquals(3, result);
    }

    @Test
    public void testIndexOfAny_NoMatch() {
        int result = StringUtils.indexOfAny("aba", new char[]{'z'});
        assertEquals(-1, result);
    }
}
