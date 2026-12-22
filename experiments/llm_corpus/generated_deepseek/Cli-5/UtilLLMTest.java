package org.apache.commons.cli;

import org.apache.commons.cli.Util;
import org.junit.Test;
import static org.junit.Assert.*;

public class UtilLLMTest {

    @Test
    public void testStripLeadingHyphens() {
        // Test with string starting with "--"
        String str1 = "--test";
        assertEquals("test", Util.stripLeadingHyphens(str1));

        // Test with string starting with "-"
        String str2 = "-test";
        assertEquals("test", Util.stripLeadingHyphens(str2));

        // Test with string not starting with "-" or "--"
        String str3 = "test";
        assertEquals("test", Util.stripLeadingHyphens(str3));

        // Test with empty string
        String str4 = "";
        assertEquals("", Util.stripLeadingHyphens(str4));

        // Test with null string
        String str5 = null;
        assertNull(Util.stripLeadingHyphens(str5));
    }
}
