package org.apache.commons.cli;

import org.junit.Test;
import static org.junit.Assert.*;

public class DefaultParserLLMTest {

    @Test
    public void testIsShortOption_ShortOption() {
        DefaultParser parser = new DefaultParser();
        assertTrue(parser.isShortOption("-S"));
    }

    @Test
    public void testIsShortOption_ShortOptionWithValue() {
        DefaultParser parser = new DefaultParser();
        assertTrue(parser.isShortOption("-S=V"));
    }

    @Test
    public void testIsShortOption_ShortOptionWithMultipleValues() {
        DefaultParser parser = new DefaultParser();
        assertTrue(parser.isShortOption("-SV1=V2"));
    }

    @Test
    public void testIsShortOption_ShortOptionWithMultipleOptions() {
        DefaultParser parser = new DefaultParser();
        assertTrue(parser.isShortOption("-S1S2"));
    }

    @Test
    public void testIsShortOption_NotShortOption() {
        DefaultParser parser = new DefaultParser();
        assertFalse(parser.isShortOption("--longOption"));
    }

    @Test
    public void testIsShortOption_EmptyString() {
        DefaultParser parser = new DefaultParser();
        assertFalse(parser.isShortOption(""));
    }

    @Test
    public void testIsShortOption_Null() {
        DefaultParser parser = new DefaultParser();
        assertFalse(parser.isShortOption(null));
    }
}
