package org.apache.commons.lang3;

import org.junit.Test;
import static org.junit.Assert.*;

public class StringUtilsLLMTest {

    @Test
    public void testIndexOfAnyWithNullString() {
        assertEquals(-1, StringUtils.indexOfAny(null, new char[]{'a', 'b'}));
    }

    @Test
    public void testIndexOfAnyWithEmptyString() {
        assertEquals(-1, StringUtils.indexOfAny("", new char[]{'a', 'b'}));
    }

    @Test
    public void testIndexOfAnyWithNullSearchArray() {
        assertEquals(-1, StringUtils.indexOfAny("test", null));
    }

    @Test
    public void testIndexOfAnyWithEmptySearchArray() {
        assertEquals(-1, StringUtils.indexOfAny("test", new char[]{}));
    }

    @Test
    public void testIndexOfAnyWithMatchingCharacterAtStart() {
        assertEquals(0, StringUtils.indexOfAny("zzabyycdxx", new char[]{'z', 'a'}));
    }

    @Test
    public void testIndexOfAnyWithMatchingCharacterInMiddle() {
        assertEquals(3, StringUtils.indexOfAny("zzabyycdxx", new char[]{'b', 'y'}));
    }

    @Test
    public void testIndexOfAnyWithNoMatchingCharacters() {
        assertEquals(-1, StringUtils.indexOfAny("aba", new char[]{'z'}));
    }
}
