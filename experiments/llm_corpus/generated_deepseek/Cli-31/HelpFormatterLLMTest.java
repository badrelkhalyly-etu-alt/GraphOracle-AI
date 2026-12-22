package org.apache.commons.cli;

import org.junit.Test;
import static org.junit.Assert.*;

public class HelpFormatterLLMTest {

    @Test
    public void testAppendOption() {
        HelpFormatter formatter = new HelpFormatter();
        StringBuffer buff = new StringBuffer();
        Option option = new Option("o", "option", true, "option description");
        option.setArgName("arg");

        // Test with required option
        formatter.appendOption(buff, option, true);
        assertEquals("-o <arg>", buff.toString());
        buff.setLength(0);

        // Test with optional option
        formatter.appendOption(buff, option, false);
        assertEquals("[-o <arg>]", buff.toString());
        buff.setLength(0);

        // Test with no argument
        option.setArgName("");
        formatter.appendOption(buff, option, true);
        assertEquals("-o", buff.toString());
        buff.setLength(0);

        // Test with no argument and optional option
        formatter.appendOption(buff, option, false);
        assertEquals("[-o]", buff.toString());
        buff.setLength(0);
    }
}
