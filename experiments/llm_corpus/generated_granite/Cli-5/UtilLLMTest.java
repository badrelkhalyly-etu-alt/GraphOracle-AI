package org.apache.commons.cli;

import static org.junit.Assert.assertEquals;

import org.junit.Test;

public class UtilLLMTest {

    @Test
    public void testStripLeadingHyphens() {
        assertEquals("stripLeadingHyphens(null) failed", "", Util.stripLeadingHyphens(null));
        assertEquals("stripLeadingHyphens(\"\") failed", "", Util.stripLeadingHyphens(""));
        assertEquals("stripLeadingHyphens(\"-\") failed", "", Util.stripLeadingHyphens("-"));
        assertEquals("stripLeadingHyphens(\"--\") failed", "", Util.stripLeadingHyphens("--"));
        assertEquals("stripLeadingHyphens(\"-a\") failed", "a", Util.stripLeadingHyphens("-a"));
        assertEquals("stripLeadingHyphens(\"--a\") failed", "a", Util.stripLeadingHyphens("--a"));
        assertEquals("stripLeadingHyphens(\"a\") failed", "a", Util.stripLeadingHyphens("a"));
    }
}
