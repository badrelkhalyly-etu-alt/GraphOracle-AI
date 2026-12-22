package org.apache.commons.lang;

import org.junit.Test;
import static org.junit.Assert.*;

public class StringUtilsLLMTest {

    @Test
    public void testContainsIgnoreCase_NullString() {
        assertFalse(StringUtils.containsIgnoreCase(null, "test"));
    }

    @Test
    public void testContainsIgnoreCase_NullSearchString() {
        assertFalse(StringUtils.containsIgnoreCase("test", null));
    }

    @Test
    public void testContainsIgnoreCase_EmptyBoth() {
        assertTrue(StringUtils.containsIgnoreCase("", ""));
    }

    @Test
    public void testContainsIgnoreCase_EmptyString() {
        assertTrue(StringUtils.containsIgnoreCase("abc", ""));
    }

    @Test
    public void testContainsIgnoreCase_ExactMatch() {
        assertTrue(StringUtils.containsIgnoreCase("abc", "a"));
    }

    @Test
    public void testContainsIgnoreCase_NotFound() {
        assertFalse(StringUtils.containsIgnoreCase("abc", "z"));
    }

    @Test
    public void testContainsIgnoreCase_IgnoreCaseMatch() {
        assertTrue(StringUtils.containsIgnoreCase("abc", "A"));
    }

    @Test
    public void testContainsIgnoreCase_IgnoreCaseNotFound() {
        assertFalse(StringUtils.containsIgnoreCase("abc", "Z"));
    }
}
