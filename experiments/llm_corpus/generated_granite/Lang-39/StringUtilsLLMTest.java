package org.apache.commons.lang3;

import static org.junit.Assert.assertEquals;

import org.junit.Test;

public class StringUtilsLLMTest {

    @Test
    public void testReplaceEach() {
        String text = "aba";
        String[] searchList = { "a" };
        String[] replacementList = { "" };
        String expectedResult = "b";
        assertEquals(expectedResult, StringUtils.replaceEach(text, searchList, replacementList));
    }

    @Test
    public void testReplaceEach_nullText() {
        String text = null;
        String[] searchList = { "a" };
        String[] replacementList = { "" };
        String expectedResult = null;
        assertEquals(expectedResult, StringUtils.replaceEach(text, searchList, replacementList));
    }

    @Test
    public void testReplaceEach_nullSearch() {
        String text = "aba";
        String[] searchList = null;
        String[] replacementList = { "" };
        String expectedResult = "aba";
        assertEquals(expectedResult, StringUtils.replaceEach(text, searchList, replacementList));
    }

    @Test
    public void testReplaceEach_nullReplacement() {
        String text = "aba";
        String[] searchList = { "a" };
        String[] replacementList = null;
        String expectedResult = "aba";
        assertEquals(expectedResult, StringUtils.replaceEach(text, searchList, replacementList));
    }

    @Test
    public void testReplaceEach_emptySearch() {
        String text = "aba";
        String[] searchList = {};
        String[] replacementList = { "" };
        String expectedResult = "aba";
        assertEquals(expectedResult, StringUtils.replaceEach(text, searchList, replacementList));
    }

    @Test
    public void testReplaceEach_emptyReplacement() {
        String text = "aba";
        String[] searchList = { "a" };
        String[] replacementList = {};
        String expectedResult = "aba";
        assertEquals(expectedResult, StringUtils.replaceEach(text, searchList, replacementList));
    }

    @Test
    public void testReplaceEach_emptyText() {
        String text = "";
        String[] searchList = { "a" };
        String[] replacementList = { "" };
        String expectedResult = "";
        assertEquals(expectedResult, StringUtils.replaceEach(text, searchList, replacementList));
    }

    @Test
    public void testReplaceEach_searchStringNotFound() {
        String text = "aba";
        String[] searchList = { "b" };
        String[] replacementList = { "x" };
        String expectedResult = "aba";
        assertEquals(expectedResult, StringUtils.replaceEach(text, searchList, replacementList));
    }

    @Test
    public void testReplaceEach_searchStringNotFound_withMultipleMatches() {
        String text = "abaaabaaab";
        String[] searchList = { "b" };
        String[] replacementList = { "x" };
        String expectedResult = "axaxaxaxax";
        assertEquals(expectedResult, StringUtils.replaceEach(text, searchList, replacementList));
    }

    @Test
    public void testReplaceEach_searchStringNotFound_withMultipleMatches_andReplaceMultiple() {
        String text = "abaaabaaab";
        String[] searchList = { "ba", "a" };
        String[] replacementList = { "x", "y" };
        String expectedResult = "xyxyxyxyxy";
        assertEquals(expectedResult, StringUtils.replaceEach(text, searchList, replacementList));
    }

    @Test
    public void testReplaceEach_searchStringNotFound_withMultipleMatches_andReplaceMultiple_withOverlapping() {
        String text = "abaaabaaab";
        String[] searchList = { "ba", "ab" };
        String[] replacementList = { "x", "y" };
        String expectedResult = "xyxyxyxyxy";
        assertEquals(expectedResult, StringUtils.replaceEach(text, searchList, replacementList));
    }

    @Test
    public void testReplaceEach_searchStringNotFound_withMultipleMatches_andReplaceMultiple_withOverlapping_andExtra() {
        String text = "abaaabaaab";
        String[] searchList = { "ba", "ab", "a" };
        String[] replacementList = { "x", "y", "z" };
        String expectedResult = "xyzxyzxyzxyz";
        assertEquals(expectedResult, StringUtils.replaceEach(text, searchList, replacementList));
    }

    @Test
    public void testReplaceEach_searchStringNotFound_withMultipleMatches_andReplaceMultiple_withOverlapping_andExtra_andNull() {
        String text = "abaaabaaab";
        String[] searchList = { "ba", "ab", "a", null };
        String[] replacementList = { "x", "y", "z", "w" };
        String expectedResult = "xyzwxyzwxyzw";
        assertEquals(expectedResult, StringUtils.replaceEach(text, searchList, replacementList));
    }

    @Test
    public void testReplaceEach_searchStringNotFound_withMultipleMatches_andReplaceMultiple_withOverlapping_andExtra_andNull_andEmpty() {
        String text = "abaaabaaab";
        String[] searchList = { "ba", "ab", "a", null, "" };
        String[] replacementList = { "x", "y", "z", "w", "v" };
        String expectedResult = "vwxyzwvxyzwvxyzwv";
        assertEquals(expectedResult, StringUtils.replaceEach(text, searchList, replacementList));
    }

    @Test
    public void testReplaceEach_searchStringNotFound_withMultipleMatches_andReplaceMultiple_withOverlapping_andExtra_andNull_andEmpty_andRepetitive() {
        String text = "abaaabaaab";
        String[] searchList = { "ba", "ab", "a", null, "", "ba", "ab", "a", null, "", "ba", "ab", "a", null, "", "ba", "ab", "a", null, "", "ba", "ab", "a", null, "", "ba", "ab", "a", null, "", "ba", "ab", "a", null, "", "ba", "ab", "a", null, "", "ba", "ab", "a", null, "", "ba", "ab", "a", null, "", "ba", "ab", "a", null, "", "ba", "ab", "a", null, "", "ba", "ab", "a", null, "", "ba", "ab", "a", null, "", "ba", "ab", "a", null, "", "ba", "ab", "a", null, "", "ba", "ab", "a", null, "", "ba", "ab", "a", null, "", "ba", "ab", "a", null, "", "ba", "ab", "a", null, "", "ba", "ab", "a", null, "", "ba", "ab", "a", null, "", "ba", "ab", "a", null, "", "ba