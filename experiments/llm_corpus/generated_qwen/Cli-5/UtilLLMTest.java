package org.apache.commons.cli;

import org.junit.Test;
import static org.junit.Assert.*;

public class UtilLLMTest {

    @Test
    public void testStripLeadingHyphensWithDoubleHyphen() {
        assertEquals("option", Util.stripLeadingHyphens("--option"));
    }

    @Test
    public void testStripLeadingHyphensWithSingleHyphen() {
        assertEquals("option", Util.stripLeadingHyphens("-option"));
    }

    @Test
    public void testStripLeadingHyphensNoHyphen() {
        assertEquals("option", Util.stripLeadingHyphens("option"));
    }

    @Test
    public void testStripLeadingHyphensEmptyString() {
        assertEquals("", Util.stripLeadingHyphens(""));
    }

    @Test
    public void testStripLeadingHyphensNullInput() {
        assertNull(Util.stripLeadingHyphens(null));
    }
}
