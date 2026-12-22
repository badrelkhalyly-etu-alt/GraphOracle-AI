package org.apache.commons.lang3;

import org.junit.Test;
import static org.junit.Assert.*;

public class StringUtilsLLMTest {

    @Test
    public void testContainsAny_nullCharSequence() {
        assertFalse(StringUtils.containsAny(null, new char[]{'a', 'b'}));
    }

    @Test
    public void testContainsAny_emptyCharSequence() {
        assertFalse(StringUtils.containsAny("", new char[]{'a', 'b'}));
    }

    @Test
    public void testContainsAny_nullSearchChars() {
        assertFalse(StringUtils.containsAny("abc", null));
    }

    @Test
    public void testContainsAny_emptySearchChars() {
        assertFalse(StringUtils.containsAny("abc", new char[]{}));
    }

    @Test
    public void testContainsAny_containsChar() {
        assertTrue(StringUtils.containsAny("abc", new char[]{'a', 'b'}));
    }

    @Test
    public void testContainsAny_doesNotContainChar() {
        assertFalse(StringUtils.containsAny("abc", new char[]{'d', 'e'}));
    }
}
