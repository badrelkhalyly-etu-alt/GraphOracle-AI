package org.apache.commons.cli;

import org.junit.Test;
import static org.junit.Assert.*;

public class UtilLLMTest {

    @Test
    public void testStripLeadingAndTrailingQuotes() {
        // Test with string that starts and ends with quotes
        assertEquals("one two", Util.stripLeadingAndTrailingQuotes("\"one two\""));

        // Test with string that starts with quote but does not end with quote
        assertEquals("one two\"", Util.stripLeadingAndTrailingQuotes("\"one two\"\""));

        // Test with string that ends with quote but does not start with quote
        assertEquals("\"one two", Util.stripLeadingAndTrailingQuotes("\"one two\""));

        // Test with string that does not start or end with quotes
        assertEquals("one two", Util.stripLeadingAndTrailingQuotes("one two"));

        // Test with empty string
        assertEquals("", Util.stripLeadingAndTrailingQuotes("\"\""));

        // Test with string that only contains quotes
        assertEquals("", Util.stripLeadingAndTrailingQuotes("\"\""));
    }
}
