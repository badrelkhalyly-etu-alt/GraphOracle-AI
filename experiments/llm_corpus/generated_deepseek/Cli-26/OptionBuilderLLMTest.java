package org.apache.commons.cli;

import org.junit.Test;
import static org.junit.Assert.*;

public class OptionBuilderLLMTest {

    @Test
    public void testCreate() {
        // Arrange
        String opt = "o";
        String description = "description";
        String longopt = "longopt";
        boolean required = false;
        boolean optionalArg = true;
        int numberOfArgs = 1;
        Class<?> type = String.class;
        String valuesep = "=";
        String argName = "argName";

        // Act
        Option option = OptionBuilder.create(opt);

        // Assert
        assertEquals("Option char should be 'o'", opt, option.getOpt());
        assertEquals("Description should be 'description'", description, option.getDescription());
        assertEquals("LongOpt should be 'longopt'", longopt, option.getLongOpt());
        assertEquals("Required should be false", required, option.isRequired());
        assertEquals("OptionalArg should be true", optionalArg, option.isOptionalArg());
        assertEquals("Number of args should be 1", numberOfArgs, option.getArgs());
        assertEquals("Type should be String.class", type, option.getType());
        assertEquals("ValueSeparator should be '='", valuesep, option.getValueSeparator());
        assertEquals("ArgName should be 'argName'", argName, option.getArgName());
    }
}
