package org.apache.commons.lang.text;

import static org.junit.Assert.*;
import org.junit.Before;
import org.junit.Test;

public class StrBuilderLLMTest {

    private StrBuilder strBuilder;

    @Before
    public void setUp() {
        strBuilder = new StrBuilder();
    }

    @Test
    public void testContains_Char_NotPresent() {
        assertFalse("Should return false when char is not present", strBuilder.contains('a'));
    }

    @Test
    public void testContains_Char_PresentAtStart() {
        strBuilder.append('a');
        assertTrue("Should return true when char is present at start", strBuilder.contains('a'));
    }

    @Test
    public void testContains_Char_PresentInMiddle() {
        strBuilder.append("abc");
        assertTrue("Should return true when char is present in middle", strBuilder.contains('b'));
    }

    @Test
    public void testContains_Char_PresentAtEnd() {
        strBuilder.append("ab");
        assertTrue("Should return true when char is present at end", strBuilder.contains('b'));
    }

    @Test
    public void testContains_EmptyStringBuilder() {
        assertFalse("Should return false for an empty string builder", strBuilder.contains('a'));
    }

    @Test
    public void testContains_MultipleOccurrences() {
        strBuilder.append("aa");
        assertTrue("Should return true when char has multiple occurrences", strBuilder.contains('a'));
    }
}
