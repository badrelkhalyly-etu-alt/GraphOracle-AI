package org.apache.commons.cli;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertNotNull;
import static org.junit.Assert.assertNull;
import static org.junit.Assert.assertTrue;

import java.util.Enumeration;
import java.util.Properties;

import org.apache.commons.cli.CommandLine;
import org.apache.commons.cli.Option;
import org.apache.commons.cli.Options;
import org.junit.Before;
import org.junit.Test;

public class ParserLLMTest {

    private Options options;
    private CommandLine cmd;

    @Before
    public void setUp() {
        options = new Options();
        cmd = new CommandLine(options);
    }

    @Test
    public void testProcessProperties() {
        // given
        options.addOption("a", false, "option a");
        options.addOption("b", true, "option b");
        options.addOption("c", true, "option c");
        Properties properties = new Properties();
        properties.setProperty("a", "true");
        properties.setProperty("b", "value b");
        properties.setProperty("c", "value c");

        // when
        new Parser().processProperties(properties, cmd);

        // then
        assertTrue(cmd.hasOption("a"));
        assertEquals("value b", cmd.getOptionValue("b"));
        assertEquals("value c", cmd.getOptionValue("c"));
    }

    @Test
    public void testProcessProperties_withInvalidValue() {
        // given
        options.addOption("a", false, "option a");
        Properties properties = new Properties();
        properties.setProperty("a", "invalid");

        // when
        new Parser().processProperties(properties, cmd);

        // then
        assertFalse(cmd.hasOption("a"));
    }

    @Test
    public void testProcessProperties_withNoValue() {
        // given
        options.addOption("a", false, "option a");
        Properties properties = new Properties();
        properties.setProperty("a", "");

        // when
        new Parser().processProperties(properties, cmd);

        // then
        assertTrue(cmd.hasOption("a"));
        assertNull(cmd.getOptionValue("a"));
    }

    @Test
    public void testProcessProperties_withNoOption() {
        // given
        Properties properties = new Properties();
        properties.setProperty("a", "true");

        // when
        new Parser().processProperties(properties, cmd);

        // then
        assertFalse(cmd.hasOption("a"));
    }

    @Test
    public void testProcessProperties_withNull() {
        // when
        new Parser().processProperties(null, cmd);

        // then
        assertNotNull(cmd);
    }
}
