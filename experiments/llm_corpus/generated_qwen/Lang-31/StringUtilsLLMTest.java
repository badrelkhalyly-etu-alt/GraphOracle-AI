package org.apache.commons.lang3;

import org.junit.Test;
import static org.junit.Assert.*;

public class StringUtilsLLMTest {

    @Test
    public void testContainsAnyWithNullCharSequence() {
        assertFalse(StringUtils.containsAny(null, new char[]{'a', 'b'}));
    }

    @Test
    public void testContainsAnyWithEmptyCharSequence() {
        assertFalse(StringUtils.containsAny("", new char[]{'a', 'b'}));
    }

    @Test
    public void testContainsAnyWithNullSearchArray() {
        assertFalse(StringUtils.containsAny("abc", null));
    }

    @Test
    public void testContainsAnyWithEmptySearchArray() {
        assertFalse(StringUtils.containsAny("abc", new char[]{}));
    }

    @Test
    public void testContainsAnyWithMatchingCharacters() {
        assertTrue(StringUtils.containsAny("zzabyycdxx", new char[]{'z', 'a'}));
    }

    @Test
    public void testContainsAnyWithNonMatchingCharacters() {
        assertFalse(StringUtils.containsAny("aba", new char[]{'z'}));
    }
}
