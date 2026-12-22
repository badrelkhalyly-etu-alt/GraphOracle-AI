package org.apache.commons.lang;

import org.junit.Test;
import static org.junit.Assert.*;

public class StringUtilsLLMTest {

    @Test
    public void testContainsIgnoreCase_BothNull() {
        assertFalse(StringUtils.containsIgnoreCase(null, null));
    }

    @Test
    public void testContainsIgnoreCase_FirstNull() {
        assertFalse(StringUtils.containsIgnoreCase(null, "test"));
    }

    @Test
    public void testContainsIgnoreCase_SecondNull() {
        assertFalse(StringUtils.containsIgnoreCase("test", null));
    }

    @Test
    public void testContainsIgnoreCase_BothEmpty() {
        assertTrue(StringUtils.containsIgnoreCase("", ""));
    }

    @Test
    public void testContainsIgnoreCase_FirstEmpty() {
        assertTrue(StringUtils.containsIgnoreCase("", "test"));
    }

    @Test
    public void testContainsIgnoreCase_SecondEmpty() {
        assertTrue(StringUtils.containsIgnoreCase("test", ""));
    }

    @Test
    public void testContainsIgnoreCase_Contains() {
        assertTrue(StringUtils.containsIgnoreCase("abc", "a"));
    }

    @Test
    public void testContainsIgnoreCase_DoesNotContain() {
        assertFalse(StringUtils.containsIgnoreCase("abc", "z"));
    }

    @Test
    public void testContainsIgnoreCase_ContainsCaseInsensitive() {
        assertTrue(StringUtils.containsIgnoreCase("abc", "A"));
    }

    @Test
    public void testContainsIgnoreCase_DoesNotContainCaseInsensitive() {
        assertFalse(StringUtils.containsIgnoreCase("abc", "Z"));
    }
}
