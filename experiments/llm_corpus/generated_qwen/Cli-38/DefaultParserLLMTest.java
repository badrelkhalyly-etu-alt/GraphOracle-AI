package org.apache.commons.cli;

import static org.junit.Assert.*;
import org.junit.Before;
import org.junit.Test;

public class DefaultParserLLMTest {

    private Options options;
    private DefaultParser parser;

    @Before
    public void setUp() {
        options = new Options();
        options.addOption("a", "optionA", false, "Description A");
        options.addOption("b", "optionB", true, "Description B");
        parser = new DefaultParser();
    }

    @Test
    public void testIsShortOption_validShortOption() {
        assertTrue(parser.isShortOption("-a"));
    }

    @Test
    public void testIsShortOption_validLongOption() {
        assertFalse(parser.isShortOption("--optionA"));
    }

    @Test
    public void testIsShortOption_invalidSingleDash() {
        assertFalse(parser.isShortOption("-"));
    }

    @Test
    public void testIsShortOption_emptyString() {
        assertFalse(parser.isShortOption(""));
    }

    @Test
    public void testIsShortOption_nullInput() {
        assertFalse(parser.isShortOption(null));
    }

    @Test
    public void testIsShortOption_concatenatedOptions() {
        assertTrue(parser.isShortOption("-ab"));
    }

    @Test
    public void testIsShortOption_optionWithEquals() {
        assertFalse(parser.isShortOption("-a=value"));
    }

    @Test
    public void testIsShortOption_optionWithoutValue() {
        assertTrue(parser.isShortOption("-b"));
    }

    @Test
    public void testIsShortOption_optionWithValue() {
        assertTrue(parser.isShortOption("-b=value"));
    }
}
