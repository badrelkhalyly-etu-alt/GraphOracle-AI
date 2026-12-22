package org.apache.commons.cli2.commandline;

import java.util.Collections;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

import junit.framework.TestCase;

public class WriteableCommandLineImplLLMTest extends TestCase {

    private WriteableCommandLineImpl commandLine;
    private Map<Option, List<String>> values;
    private Map<Option, List<String>> defaultValues;

    @Override
    protected void setUp() throws Exception {
        super.setUp();
        commandLine = new WriteableCommandLineImpl(null);
        values = new HashMap<>();
        defaultValues = new HashMap<>();
        commandLine.setValues(values);
        commandLine.setDefaultValues(defaultValues);
    }

    public void testGetValuesWithNoValuesAndNoDefaultValues() {
        Option option = new Option("test", false, "test option");
        List<String> result = commandLine.getValues(option, null);
        assertTrue(result.isEmpty());
    }

    public void testGetValuesWithValuesButNoDefaultValues() {
        Option option = new Option("test", false, "test option");
        List<String> optionValues = Collections.singletonList("value1");
        values.put(option, optionValues);
        List<String> result = commandLine.getValues(option, null);
        assertEquals(optionValues, result);
    }

    public void testGetValuesWithNoValuesButDefaultValues() {
        Option option = new Option("test", false, "test option");
        List<String> defaultOptionValues = Collections.singletonList("default1");
        defaultValues.put(option, defaultOptionValues);
        List<String> result = commandLine.getValues(option, null);
        assertEquals(defaultOptionValues, result);
    }

    public void testGetValuesWithBothValuesAndDefaultValues() {
        Option option = new Option("test", false, "test option");
        List<String> optionValues = Collections.singletonList("value1");
        List<String> defaultOptionValues = Collections.singletonList("default1");
        values.put(option, optionValues);
        defaultValues.put(option, defaultOptionValues);
        List<String> result = commandLine.getValues(option, null);
        assertEquals(optionValues, result);
    }

    public void testGetValuesWithEmptyValuesAndNoDefaultValues() {
        Option option = new Option("test", false, "test option");
        List<String> emptyOptionValues = Collections.emptyList();
        values.put(option, emptyOptionValues);
        List<String> result = commandLine.getValues(option, null);
        assertTrue(result.isEmpty());
    }

    public void testGetValuesWithEmptyValuesButDefaultValues() {
        Option option = new Option("test", false, "test option");
        List<String> defaultOptionValues = Collections.singletonList("default1");
        defaultValues.put(option, defaultOptionValues);
        List<String> result = commandLine.getValues(option, null);
        assertEquals(defaultOptionValues, result);
    }

    public void testGetValuesWithDefaultValuesAsSpecified() {
        Option option = new Option("test", false, "test option");
        List<String> defaultOptionValues = Collections.singletonList("default1");
        defaultValues.put(option, defaultOptionValues);
        List<String> result = commandLine.getValues(option, Collections.singletonList("specified1"));
        assertEquals(Collections.singletonList("specified1"), result);
    }

    public void testGetValuesWithNullDefaultValues() {
        Option option = new Option("test", false, "test option");
        List<String> result = commandLine.getValues(option, null);
        assertTrue(result.isEmpty());
    }

    public void testGetValuesWithNullValuesAndNullDefaultValues() {
        Option option = new Option("test", false, "test option");
        List<String> result = commandLine.getValues(option, null);
        assertTrue(result.isEmpty());
    }
}
