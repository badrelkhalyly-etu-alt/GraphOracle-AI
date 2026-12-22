package org.apache.commons.cli2.commandline;

import org.junit.Test;
import static org.junit.Assert.*;
import java.util.ArrayList;
import java.util.List;
import org.apache.commons.cli2.commandline.WriteableCommandLineImpl;

public class WriteableCommandLineImplLLMTest {

    @Test
    public void testGetValues() {
        WriteableCommandLineImpl cmd = new WriteableCommandLineImpl();
        Option option = new Option("test", false, true, false);
        List<String> defaultValues = new ArrayList<>();
        defaultValues.add("default1");
        defaultValues.add("default2");

        // Test when values is null and defaultValues is not empty
        cmd.values.put(option, null);
        List<String> result = cmd.getValues(option, defaultValues);
        assertEquals(defaultValues, result);

        // Test when values is empty and defaultValues is not empty
        cmd.values.put(option, new ArrayList<>());
        result = cmd.getValues(option, defaultValues);
        assertEquals(defaultValues, result);

        // Test when values is null and defaultValues is null
        cmd.values.put(option, null);
        cmd.defaultValues.put(option, defaultValues);
        result = cmd.getValues(option, null);
        assertEquals(defaultValues, result);

        // Test when values is empty and defaultValues is null
        cmd.values.put(option, new ArrayList<>());
        result = cmd.getValues(option, null);
        assertEquals(new ArrayList<>(), result);

        // Test when values is not null and defaultValues is not null
        List<String> values = new ArrayList<>();
        values.add("value1");
        values.add("value2");
        cmd.values.put(option, values);
        result = cmd.getValues(option, defaultValues);
        assertEquals(values, result);
    }
}
