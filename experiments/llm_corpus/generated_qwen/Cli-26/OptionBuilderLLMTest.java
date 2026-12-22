package org.apache.commons.cli;

import org.junit.BeforeClass;
import org.junit.Test;

import static org.junit.Assert.*;

public class OptionBuilderLLMTest {

    private static OptionBuilder optionBuilder;

    @BeforeClass
    public static void setUp() {
        optionBuilder = OptionBuilder.withDescription("description")
                .withLongOpt("longopt")
                .isRequired(true)
                .hasOptionalArg(false)
                .withNumberOfArgs(1)
                .withType(String.class)
                .withValueSeparator('=')
                .withArgName("argName");
    }

    @Test(expected = IllegalArgumentException.class)
    public void testCreateWithInvalidChar() {
        OptionBuilder.create("?");
    }

    @Test
    public void testCreateWithValidChar() {
        Option option = OptionBuilder.create("a");
        assertEquals("a", option.getOpt());
        assertEquals("description", option.getDescription());
        assertEquals("longopt", option.getLongOpt());
        assertTrue(option.isRequired());
        assertFalse(option.hasOptionalArg());
        assertEquals(1, option.getNumberOfArgs());
        assertEquals(String.class, option.getType());
        assertEquals('=', option.getValueSeparator());
        assertEquals("argName", option.getArgName());
    }
}
