package org.apache.commons.cli;

import static org.junit.Assert.*;
import org.junit.Before;
import org.junit.Test;

public class DefaultParserLLMTest {

    private Options options;

    @Before
    public void setUp() throws Exception {
        options = new Options();
        options.addOption("S", "short-option", false, "A short option");
        options.addOption("L", "long-option", true, "A long option");
    }

    @Test
    public void testIsShortOption_validShortOption() {
        assertTrue(DefaultParser.isShortOption("-S"));
    }

    @Test
    public void testIsShortOption_validLongOption() {
        assertFalse(DefaultParser.isShortOption("--long-option"));
    }

    @Test
    public void testIsShortOption_invalidSingleDash() {
        assertFalse(DefaultParser.isShortOption("-"));
    }

    @Test
    public void testIsShortOption_emptyString() {
        assertFalse(DefaultParser.isShortOption(""));
    }

    @Test
    public void testIsShortOption_nullString() {
        assertFalse(DefaultParser.isShortOption(null));
    }

    @Test
    public void testIsShortOption_shortOptionWithEquals() {
        assertFalse(DefaultParser.isShortOption("-S=value"));
    }

    @Test
    public void testIsShortOption_longOptionWithEquals() {
        assertFalse(DefaultParser.isShortOption("--long-option=value"));
    }

    @Test
    public void testIsShortOption_multipleShortOptions() {
        assertTrue(DefaultParser.isShortOption("-SL"));
    }

    @Test
    public void testIsShortOption_singleCharacterOption() {
        assertFalse(DefaultParser.isShortOption("-a"));
    }
}
