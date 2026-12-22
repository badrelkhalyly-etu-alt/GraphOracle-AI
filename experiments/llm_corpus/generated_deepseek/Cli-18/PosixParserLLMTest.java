package org.apache.commons.cli;

import org.apache.commons.cli.*;
import org.junit.*;
import static org.junit.Assert.*;

public class PosixParserLLMTest {

    private PosixParser parser;
    private Options options;

    @Before
    public void setUp() {
        parser = new PosixParser();
        options = new Options();
        options.addOption("a", "add", false, "addition");
        options.addOption("s", "subtract", false, "subtraction");
    }

    @Test
    public void testFlatten() {
        String[] arguments = {"-a", "--", "-s", "value"};
        String[] expected = {"-a", "--", "-s", "value"};
        assertArrayEquals(expected, parser.flatten(options, arguments, false));

        arguments = {"-a", "-s", "value"};
        expected = {"-a", "-s", "value"};
        assertArrayEquals(expected, parser.flatten(options, arguments, false));

        arguments = {"-a", "value", "-s"};
        expected = {"-a", "value", "-s"};
        assertArrayEquals(expected, parser.flatten(options, arguments, false));

        arguments = {"value1", "--", "-a", "value2"};
        expected = {"value1", "--", "-a", "value2"};
        assertArrayEquals(expected, parser.flatten(options, arguments, false));

        arguments = {"value1", "-a", "value2"};
        expected = {"value1", "-a", "value2"};
        assertArrayEquals(expected, parser.flatten(options, arguments, false));

        arguments = {"value1", "-a=value2"};
        expected = {"value1", "-a", "value2"};
        assertArrayEquals(expected, parser.flatten(options, arguments, false));

        arguments = {"value1", "--add=value2"};
        expected = {"value1", "--add", "value2"};
        assertArrayEquals(expected, parser.flatten(options, arguments, false));

        arguments = {"-a", "value1", "value2"};
        expected = {"-a", "value1", "value2"};
        assertArrayEquals(expected, parser.flatten(options, arguments, true));
    }
}
