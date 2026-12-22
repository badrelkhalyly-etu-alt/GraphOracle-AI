package org.apache.commons.cli;

import java.util.Properties;

import junit.framework.TestCase;

public class DefaultParserLLMTest extends TestCase {

    private DefaultParser parser;
    private Options options;
    private CommandLine cmd;

    protected void setUp() throws Exception {
        super.setUp();
        parser = new DefaultParser();
        options = new Options();
        cmd = new CommandLine();
    }

    public void testHandlePropertiesWithNullProperties() {
        Properties properties = null;
        try {
            parser.handleProperties(properties);
        } catch (ParseException e) {
            fail("Expected no exception when handling null properties");
        }
    }

    public void testHandlePropertiesWithEmptyProperties() {
        Properties properties = new Properties();
        parser.handleProperties(properties);
        assertTrue(cmd.isEmpty());
    }

    public void testHandlePropertiesWithValidBooleanOption() {
        options.addOption(Option.builder("a").hasArg(false).build());
        Properties properties = new Properties();
        properties.setProperty("a", "true");
        parser.handleProperties(properties);
        assertTrue(cmd.hasOption("a"));
    }

    public void testHandlePropertiesWithInvalidBooleanOption() {
        options.addOption(Option.builder("b").hasArg(false).build());
        Properties properties = new Properties();
        properties.setProperty("b", "false");
        parser.handleProperties(properties);
        assertFalse(cmd.hasOption("b"));
    }

    public void testHandlePropertiesWithValidArgumentOption() {
        options.addOption(Option.builder("c").hasArg(true).build());
        Properties properties = new Properties();
        properties.setProperty("c", "value");
        parser.handleProperties(properties);
        assertTrue(cmd.hasOption("c"));
        assertEquals("value", cmd.getOptionValue("c"));
    }

    public void testHandlePropertiesWithMultipleArgumentsOption() {
        options.addOption(Option.builder("d").hasArgs().build());
        Properties properties = new Properties();
        properties.setProperty("d", "value1,value2");
        parser.handleProperties(properties);
        assertTrue(cmd.hasOption("d"));
        assertArrayEquals(new String[]{"value1", "value2"}, cmd.getOptionValues("d"));
    }

    public void testHandlePropertiesWithGroupedOptions() {
        OptionGroup group = new OptionGroup();
        group.addOption(Option.builder("e").hasArg(false).build());
        group.addOption(Option.builder("f").hasArg(false).build());
        options.addOptionGroup(group);

        Properties properties = new Properties();
        properties.setProperty("e", "true");
        parser.handleProperties(properties);
        assertTrue(cmd.hasOption("e"));
        assertFalse(cmd.hasOption("f"));

        properties.clear();
        properties.setProperty("f", "true");
        parser.handleProperties(properties);
        assertTrue(cmd.hasOption("f"));
        assertFalse(cmd.hasOption("e"));
    }
}
