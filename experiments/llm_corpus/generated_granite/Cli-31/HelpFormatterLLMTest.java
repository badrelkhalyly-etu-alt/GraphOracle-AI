package org.apache.commons.cli;

import static org.junit.Assert.assertEquals;

import org.apache.commons.cli.HelpFormatter;
import org.apache.commons.cli.Option;
import org.junit.Test;

public class HelpFormatterLLMTest {

    @Test
    public void testAppendOption() {
        HelpFormatter formatter = new HelpFormatter();
        StringBuffer buff = new StringBuffer();
        Option option = new Option("o", "option", true, "option description");

        formatter.appendOption(buff, option, false);

        assertEquals("-o <option>", buff.toString());
    }
}
