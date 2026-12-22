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
        options.addOption("a", false, "Option a");
        options.addOption("b", true, "Option b");
        options.addOption("c", false, "Option c");
    }

    @Test
    public void testFlatten() {
        String[] arguments = {"-a", "-bvalue", "--", "-c", "value"};
        String[] expected = {"-a", "-bvalue", "--", "-c", "value"};
        assertArrayEquals(expected, parser.flatten(options, arguments, false));

        arguments = new String[]{"-a", "-bvalue", "value2"};
        expected = new String[]{"-a", "-bvalue", "value2"};
        assertArrayEquals(expected, parser.flatten(options, arguments, false));

        arguments = new String[]{"-a", "-bvalue", "--", "-c"};
        expected = new String[]{"-a", "-bvalue", "--", "-c"};
        assertArrayEquals(expected, parser.flatten(options, arguments, false));

        arguments = new String[]{"-a", "-bvalue", "value2"};
        expected = new String[]{"-a", "-bvalue", "value2"};
        assertArrayEquals(expected, parser.flatten(options, arguments, true));

        arguments = new String[]{"-a", "-bvalue", "--", "-c"};
        expected = new String[]{"-a", "-bvalue", "--", "-c"};
        assertArrayEquals(expected, parser.flatten(options, arguments, true));
    }
}
