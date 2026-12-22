package org.apache.commons.lang3;

import org.junit.BeforeClass;
import org.junit.Test;

import static org.junit.Assert.*;

public class StringUtilsLLMTest {

    @BeforeClass
    public static void setUpClass() {
        // Initialization code if needed
    }

    @Test
    public void testReplaceEach_NullText() {
        assertNull(StringUtils.replaceEach(null, new String[]{"a"}, new String[]{"b"}, false, 10));
    }

    @Test
    public void testReplaceEach_EmptyText() {
        assertEquals("", StringUtils.replaceEach("", new String[]{"a"}, new String[]{"b"}, false, 10));
    }

    @Test
    public void testReplaceEach_NullSearchList() {
        assertEquals("aba", StringUtils.replaceEach("aba", null, new String[]{"b"}, false, 10));
    }

    @Test
    public void testReplaceEach_EmptySearchList() {
        assertEquals("aba", StringUtils.replaceEach("aba", new String[0], new String[]{"b"}, false, 10));
    }

    @Test
    public void testReplaceEach_NullReplacementList() {
        assertEquals("aba", StringUtils.replaceEach("aba", new String[]{"a"}, null, false, 10));
    }

    @Test
    public void testReplaceEach_EmptyReplacementList() {
        assertEquals("aba", StringUtils.replaceEach("aba", new String[]{"a"}, new String[0], false, 10));
    }

    @Test
    public void testReplaceEach_NoMatches() {
        assertEquals("abcde", StringUtils.replaceEach("abcde", new String[]{"f"}, new String[]{"g"}, false, 10));
    }

    @Test
    public void testReplaceEach_SingleMatch() {
        assertEquals("wcte", StringUtils.replaceEach("abcde", new String[]{"ab", "d"}, new String[]{"w", "t"}, false, 10));
    }

    @Test(expected = IllegalArgumentException.class)
    public void testReplaceEach_CircularReference() {
        StringUtils.replaceEach("abcde", new String[]{"ab", "d"}, new String[]{"d", "ab"}, false, 10);
    }

    @Test
    public void testReplaceEach_RepeatFalse() {
        assertEquals("wcte", StringUtils.replaceEach("abcde", new String[]{"ab", "d"}, new String[]{"w", "t"}, false, 10));
    }

    @Test
    public void testReplaceEach_RepeatTrue() {
        assertEquals("tcte", StringUtils.replaceEach("abcde", new String[]{"ab", "d"}, new String[]{"d", "t"}, true, 10));
    }

    @Test(expected = IllegalStateException.class)
    public void testReplaceEach_TimeToLiveNegative() {
        StringUtils.replaceEach("abcde", new String[]{"ab", "d"}, new String[]{"d", "t"}, false, -1);
    }
}
