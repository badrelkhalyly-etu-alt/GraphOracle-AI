package org.apache.commons.cli;

import java.util.Properties;

import junit.framework.TestCase;

public class ParserLLMTest extends TestCase {

    private Parser parser;
    private CommandLine cmd;
    private Properties properties;

    @Override
    protected void setUp() throws Exception {
        super.setUp();
        parser = new Parser();
        cmd = new DefaultParser().parse(new Options(), new String[0]);
        properties = new Properties();
    }

    public void testProcessPropertiesWithNullProperties() {
        parser.processProperties(null);
        assertTrue(cmd.getOptions().isEmpty());
    }

    public void testProcessPropertiesWithEmptyProperties() {
        parser.processProperties(properties);
        assertTrue(cmd.getOptions().isEmpty());
    }

    public void testProcessPropertiesWithValidBooleanProperty() {
        properties.setProperty("option", "true");
        parser.processProperties(properties);
        assertTrue(cmd.hasOption("option"));
    }

    public void testProcessPropertiesWithInvalidBooleanProperty() {
        properties.setProperty("option", "false");
        parser.processProperties(properties);
        assertFalse(cmd.hasOption("option"));
    }

    public void testProcessPropertiesWithValidStringProperty() {
        properties.setProperty("option", "value");
        parser.processProperties(properties);
        assertTrue(cmd.hasOption("option"));
    }

    public void testProcessPropertiesWithNoArgumentOption() {
        properties.setProperty("option", "value");
        parser.processProperties(properties);
        assertEquals(1, cmd.getOptionValues("option").length);
        assertEquals("value", cmd.getOptionValue("option"));
    }

    public void testProcessPropertiesWithMultipleValues() {
        properties.setProperty("option", "value1,value2");
        parser.processProperties(properties);
        assertEquals(2, cmd.getOptionValues("option").length);
        assertEquals("value1", cmd.getOptionValue("option", 0));
        assertEquals("value2", cmd.getOptionValue("option", 1));
    }

    public void testProcessPropertiesWithNonExistentOption() {
        properties.setProperty("nonexistent", "value");
        parser.processProperties(properties);
        assertFalse(cmd.hasOption("nonexistent"));
    }

    public void testProcessPropertiesWithExceptionHandling() {
        properties.setProperty("option", "invalid_value");
        parser.processProperties(properties);
        assertFalse(cmd.hasOption("option"));
    }
}
