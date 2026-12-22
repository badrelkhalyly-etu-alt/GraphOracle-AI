package org.apache.commons.cli;

import org.junit.Before;
import org.junit.Test;

import java.util.Arrays;

import static org.junit.Assert.assertEquals;

public class HelpFormatterLLMTest {

    private HelpFormatter helpFormatter;

    @Before
    public void setUp() {
        helpFormatter = new HelpFormatter();
    }

    @Test
    public void testAppendOption_RequiredShortOption() {
        Option option = new Option("a", "arg", true, "description");
        StringBuilder buffer = new StringBuilder();
        helpFormatter.appendOption(buffer, option, true);
        assertEquals("-a <arg>", buffer.toString());
    }

    @Test
    public void testAppendOption_RequiredLongOption() {
        Option option = new Option(null, "longarg", true, "description");
        StringBuilder buffer = new StringBuilder();
        helpFormatter.appendOption(buffer, option, true);
        assertEquals("--longarg <arg>", buffer.toString());
    }

    @Test
    public void testAppendOption_OptionalShortOption() {
        Option option = new Option("b", "arg", true, "description");
        StringBuilder buffer = new StringBuilder();
        helpFormatter.appendOption(buffer, option, false);
        assertEquals("[ -b <arg>]", buffer.toString());
    }

    @Test
    public void testAppendOption_OptionalLongOption() {
        Option option = new Option(null, "longarg", true, "description");
        StringBuilder buffer = new StringBuilder();
        helpFormatter.appendOption(buffer, option, false);
        assertEquals("[ --longarg <arg>]", buffer.toString());
    }

    @Test
    public void testAppendOption_NoArgumentShortOption() {
        Option option = new Option("c", "noarg", false, "description");
        StringBuilder buffer = new StringBuilder();
        helpFormatter.appendOption(buffer, option, true);
        assertEquals("-c", buffer.toString());
    }

    @Test
    public void testAppendOption_NoArgumentLongOption() {
        Option option = new Option(null, "nolongarg", false, "description");
        StringBuilder buffer = new StringBuilder();
        helpFormatter.appendOption(buffer, option, true);
        assertEquals("--nolongarg", buffer.toString());
    }

    @Test
    public void testAppendOption_NoArgumentOptionalShortOption() {
        Option option = new Option("d", "noarg", false, "description");
        StringBuilder buffer = new StringBuilder();
        helpFormatter.appendOption(buffer, option, false);
        assertEquals("[ -d ]", buffer.toString());
    }

    @Test
    public void testAppendOption_NoArgumentOptionalLongOption() {
        Option option = new Option(null, "nolongarg", false, "description");
        StringBuilder buffer = new StringBuilder();
        helpFormatter.appendOption(buffer, option, false);
        assertEquals("[ --nolongarg ]", buffer.toString());
    }
}
