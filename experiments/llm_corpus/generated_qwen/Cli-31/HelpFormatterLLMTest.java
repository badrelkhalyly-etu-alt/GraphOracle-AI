package org.apache.commons.cli;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertTrue;

import java.util.Arrays;

import org.junit.Before;
import org.junit.Test;

public class HelpFormatterLLMTest {

    private HelpFormatter formatter;

    @Before
    public void setUp() {
        formatter = new HelpFormatter();
    }

    @Test
    public void testAppendOptionWithShortOptAndRequired() {
        Option option = new Option("a", "arg", true, "description");
        StringBuilder buffer = new StringBuilder();
        formatter.appendOption(buffer, option, true);
        assertEquals("-a <arg>", buffer.toString());
    }

    @Test
    public void testAppendOptionWithLongOptAndRequired() {
        Option option = new Option(null, "long-arg", true, "description");
        StringBuilder buffer = new StringBuilder();
        formatter.appendOption(buffer, option, true);
        assertEquals("--long-arg <arg>", buffer.toString());
    }

    @Test
    public void testAppendOptionWithShortOptAndOptional() {
        Option option = new Option("b", "optional-arg", true, "description");
        StringBuilder buffer = new StringBuilder();
        formatter.appendOption(buffer, option, false);
        assertEquals("[ -b <optional-arg>]", buffer.toString());
    }

    @Test
    public void testAppendOptionWithLongOptAndOptional() {
        Option option = new Option(null, "optional-long-arg", true, "description");
        StringBuilder buffer = new StringBuilder();
        formatter.appendOption(buffer, option, false);
        assertEquals("[ --optional-long-arg <optional-long-arg>]", buffer.toString());
    }

    @Test
    public void testAppendOptionWithoutValue() {
        Option option = new Option("c", "no-value", false, "description");
        StringBuilder buffer = new StringBuilder();
        formatter.appendOption(buffer, option, true);
        assertEquals("-c", buffer.toString());
    }

    @Test
    public void testAppendOptionWithoutValueOptional() {
        Option option = new Option("d", "no-value-optional", false, "description");
        StringBuilder buffer = new StringBuilder();
        formatter.appendOption(buffer, option, false);
        assertEquals("[ -d]", buffer.toString());
    }

    @Test
    public void testAppendOptionWithValueButNoArgName() {
        Option option = new Option("e", "value-no-name", true, "description");
        StringBuilder buffer = new StringBuilder();
        formatter.appendOption(buffer, option, true);
        assertEquals("-e <value-no-name>", buffer.toString());
    }

    @Test
    public void testAppendOptionWithLongOptAndNonBlankArgName() {
        Option option = new Option(null, "non-blank-arg", true, "description");
        option.setArgName("non-blank");
        StringBuilder buffer = new StringBuilder();
        formatter.appendOption(buffer, option, true);
        assertEquals("--non-blank-arg <non-blank>", buffer.toString());
    }

    @Test
    public void testAppendOptionWithShortOptAndNonBlankArgName() {
        Option option = new Option("f", "non-blank-arg-short", true, "description");
        option.setArgName("non-blank");
        StringBuilder buffer = new StringBuilder();
        formatter.appendOption(buffer, option, true);
        assertEquals("-f <non-blank>", buffer.toString());
    }
}
