package org.apache.commons.cli;

import static org.junit.Assert.*;
import org.junit.Before;
import org.junit.Test;

public class ParserLLMTest {

    private Parser parser;
    private Option optA;
    private Option optB;
    private CommandLine cmd;

    @Before
    public void setUp() {
        parser = new Parser();
        optA = new Option("a", "option A", false, "description for option A");
        optB = new Option("b", "option B", false, "description for option B");
        parser.addOption(optA);
        parser.addOption(optB);
    }

    @Test(expected = MissingOptionException.class)
    public void testCheckRequiredOptions_MissingRequiredOption() throws Exception {
        // No options provided, so both are required but missing
        parser.checkRequiredOptions();
    }

    @Test
    public void testCheckRequiredOptions_AllRequiredOptionsPresent() throws Exception {
        // Add both required options to the command line
        cmd = new DefaultParser().parse(parser.getOptions(), new String[]{"-a", "-b"});
        parser.setCommandLine(cmd);
        parser.checkRequiredOptions(); // Should not throw an exception
    }

    @Test(expected = MissingOptionException.class)
    public void testCheckRequiredOptions_SomeRequiredOptionsMissing() throws Exception {
        // Only one required option is provided
        cmd = new DefaultParser().parse(parser.getOptions(), new String[]{"-a"});
        parser.setCommandLine(cmd);
        parser.checkRequiredOptions(); // Should throw an exception
    }
}
