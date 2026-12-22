package org.apache.commons.cli;

import org.junit.Test;
import static org.junit.Assert.*;

public class UtilLLMTest {

    @Test
    public void testStripLeadingAndTrailingQuotes_WithQuotes() {
        assertEquals("one two", Util.stripLeadingAndTrailingQuotes("\"one two\""));
    }

    @Test
    public void testStripLeadingAndTrailingQuotes_NoQuotes() {
        assertEquals("one two", Util.stripLeadingAndTrailingQuotes("one two"));
    }

    @Test
    public void testStripLeadingAndTrailingQuotes_LeadingQuoteOnly() {
        assertEquals("one two\"", Util.stripLeadingAndTrailingQuotes("\"one two\""));
    }

    @Test
    public void testStripLeadingAndTrailingQuotes_TrailingQuoteOnly() {
        assertEquals("\"one two", Util.stripLeadingAndTrailingQuotes("\"one two\""));
    }

    @Test
    public void testStripLeadingAndTrailingQuotes_EmptyString() {
        assertEquals("", Util.stripLeadingAndTrailingQuotes(""));
    }

    @Test
    public void testStripLeadingAndTrailingQuotes_SingleQuote() {
        assertEquals("'", Util.stripLeadingAndTrailingQuotes("'"));
    }

    @Test
    public void testStripLeadingAndTrailingQuotes_MultipleQuotes() {
        assertEquals("one two three", Util.stripLeadingAndTrailingQuotes("\"one two three\""));
    }
}
