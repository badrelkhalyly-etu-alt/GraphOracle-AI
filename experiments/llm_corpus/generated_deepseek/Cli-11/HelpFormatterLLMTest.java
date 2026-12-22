package org.apache.commons.cli;

import org.junit.Test;
import static org.junit.Assert.*;

public class HelpFormatterLLMTest {

    @Test
    public void testAppendOption() {
        StringBuffer buff = new StringBuffer();
        Option option = new Option("o", "option", true, "option description");

        // Test with required option
        HelpFormatter.appendOption(buff, option, true);
        assertEquals("[-o <option>]", buff.toString());
        buff.setLength(0); // reset buffer

        // Test with optional option
        HelpFormatter.appendOption(buff, option, false);
        assertEquals("[-o <option>]", buff.toString());
        buff.setLength(0); // reset buffer

        // Test with option without argument
        Option optionWithoutArg = new Option("o", "option");
        HelpFormatter.appendOption(buff, optionWithoutArg, true);
        assertEquals("[-o]", buff.toString());
        buff.setLength(0); // reset buffer

        // Test with option without argument but required
        HelpFormatter.appendOption(buff, optionWithoutArg, false);
        assertEquals("[-o]", buff.toString());
        buff.setLength(0); // reset buffer
    }
}
