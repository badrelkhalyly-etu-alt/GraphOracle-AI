package org.apache.commons.lang3;

import org.junit.Test;
import static org.junit.Assert.*;

public class StringUtilsLLMTest {

    @Test
    public void testReplaceEach_normalCase() {
        String text = "abcde";
        String[] searchList = {"ab", "d"};
        String[] replacementList = {"w", "t"};
        String expected = "wcte";
        String actual = StringUtils.replaceEach(text, searchList, replacementList, false, 10);
        assertEquals(expected, actual);
    }

    @Test
    public void testReplaceEach_repeatCase() {
        String text = "abcde";
        String[] searchList = {"ab", "d"};
        String[] replacementList = {"d", "t"};
        String expected = "tcte";
        String actual = StringUtils.replaceEach(text, searchList, replacementList, true, 10);
        assertEquals(expected, actual);
    }

    @Test
    public void testReplaceEach_replacementGreaterThanSearch() {
        String text = "abcde";
        String[] searchList = {"ab", "d"};
        String[] replacementList = {"abc", "de"};
        String expected = "abcde";
        String actual = StringUtils.replaceEach(text, searchList, replacementList, false, 10);
        assertEquals(expected, actual);
    }

    @Test
    public void testReplaceEach_nullText() {
        String text = null;
        String[] searchList = {"ab", "d"};
        String[] replacementList = {"w", "t"};
        String actual = StringUtils.replaceEach(text, searchList, replacementList, false, 10);
        assertNull(actual);
    }

    @Test
    public void testReplaceEach_emptyText() {
        String text = "";
        String[] searchList = {"ab", "d"};
        String[] replacementList = {"w", "t"};
        String expected = "";
        String actual = StringUtils.replaceEach(text, searchList, replacementList, false, 10);
        assertEquals(expected, actual);
    }

    @Test
    public void testReplaceEach_nullSearchList() {
        String text = "abcde";
        String[] searchList = null;
        String[] replacementList = {"w", "t"};
        String expected = "abcde";
        String actual = StringUtils.replaceEach(text, searchList, replacementList, false, 10);
        assertEquals(expected, actual);
    }

    @Test
    public void testReplaceEach_emptySearchList() {
        String text = "abcde";
        String[] searchList = {};
        String[] replacementList = {"w", "t"};
        String expected = "abcde";
        String actual = StringUtils.replaceEach(text, searchList, replacementList, false, 10);
        assertEquals(expected, actual);
    }

    @Test
    public void testReplaceEach_nullReplacementList() {
        String text = "abcde";
        String[] searchList = {"ab", "d"};
        String[] replacementList = null;
        String expected = "abcde";
        String actual = StringUtils.replaceEach(text, searchList, replacementList, false, 10);
        assertEquals(expected, actual);
    }

    @Test
    public void testReplaceEach_emptyReplacementList() {
        String text = "abcde";
        String[] searchList = {"ab", "d"};
        String[] replacementList = {};
        String expected = "abcde";
        String actual = StringUtils.replaceEach(text, searchList, replacementList, false, 10);
        assertEquals(expected, actual);
    }

    @Test(expected = IllegalArgumentException.class)
    public void testReplaceEach_searchListAndReplacementListLengthMismatch() {
        String text = "abcde";
        String[] searchList = {"ab", "d", "e"};
        String[] replacementList = {"w", "t"};
        StringUtils.replaceEach(text, searchList, replacementList, false, 10);
    }

    @Test(expected = IllegalStateException.class)
    public void testReplaceEach_negativeTimeToLive() {
        String text = "abcde";
        String[] searchList = {"ab", "d"};
        String[] replacementList = {"w", "t"};
        StringUtils.replaceEach(text, searchList, replacementList, false, -1);
    }
}
