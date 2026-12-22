package org.apache.commons.codec.language;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertTrue;

import org.junit.Before;
import org.junit.Test;

public class SoundexLLMTest {

    private Soundex soundex;

    @Before
    public void setUp() {
        soundex = new Soundex();
    }

    @Test(expected = IllegalArgumentException.class)
    public void testGetMappingCodeThrowsExceptionForInvalidCharacter() {
        soundex.getMappingCode("INVALID", 0);
    }

    @Test
    public void testGetMappingCodeReturnsCorrectCodeForSingleCharacter() {
        assertEquals('B', soundex.getMappingCode("BOB", 0));
    }

    @Test
    public void testGetMappingCodeAppliesHWRule() {
        assertEquals(0, soundex.getMappingCode("HOW", 2));
        assertEquals(0, soundex.getMappingCode("WHY", 2));
    }

    @Test
    public void testGetMappingCodeDoesNotApplyHWRuleForNonConsecutiveHW() {
        assertEquals('H', soundex.getMappingCode("HELLO", 1));
        assertEquals('W', soundex.getMappingCode("WORLD", 1));
    }

    @Test
    public void testGetMappingCodeHandlesLeadingHW() {
        assertEquals(0, soundex.getMappingCode("HAWAII", 1));
        assertEquals(0, soundex.getMappingCode("WAHOO", 1));
    }

    @Test
    public void testGetMappingCodeHandlesTrailingHW() {
        assertEquals(0, soundex.getMappingCode("SCHOOL", 5));
        assertEquals(0, soundex.getMappingCode("TOWN", 3));
    }

    @Test
    public void testGetMappingCodeHandlesMultipleConsecutiveHW() {
        assertEquals(0, soundex.getMappingCode("HOWDY", 2));
        assertEquals(0, soundex.getMappingCode("WOW", 2));
    }

    @Test
    public void testGetMappingCodeHandlesMixedCases() {
        assertEquals('B', soundex.getMappingCode("bOb", 0));
        assertEquals('O', soundex.getMappingCode("oB", 1));
        assertEquals('B', soundex.getMappingCode("BoB", 0));
    }

    @Test
    public void testGetMappingCodeHandlesEmptyString() {
        try {
            soundex.getMappingCode("", 0);
        } catch (IllegalArgumentException e) {
            assertTrue(e.getMessage().contains("Input string is empty"));
        }
    }

    @Test
    public void testGetMappingCodeHandlesNullString() {
        try {
            soundex.getMappingCode(null, 0);
        } catch (NullPointerException e) {
            assertTrue(e.getMessage().contains("Input string is null"));
        }
    }
}
