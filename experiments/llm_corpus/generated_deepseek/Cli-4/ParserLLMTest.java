package org.apache.commons.cli;

import org.junit.Test;
import static org.junit.Assert.*;
import java.util.ArrayList;
import java.util.List;

public class ParserLLMTest {

    @Test
    public void testCheckRequiredOptions() {
        Parser parser = new Parser();
        List<String> requiredOptions = new ArrayList<>();
        requiredOptions.add("option1");
        requiredOptions.add("option2");
        parser.setRequiredOptions(requiredOptions);

        try {
            parser.checkRequiredOptions();
            fail("Expected MissingOptionException");
        } catch (MissingOptionException e) {
            assertEquals("option1option2", e.getMessage());
        }
    }

    @Test
    public void testCheckRequiredOptionsNone() {
        Parser parser = new Parser();
        List<String> requiredOptions = new ArrayList<>();
        parser.setRequiredOptions(requiredOptions);

        try {
            parser.checkRequiredOptions();
        } catch (MissingOptionException e) {
            fail("No required options should throw exception");
        }
    }
}
