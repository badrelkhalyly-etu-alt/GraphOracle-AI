package org.apache.commons.cli;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertNotNull;
import static org.junit.Assert.assertTrue;
import static org.junit.Assert.fail;

import java.util.Iterator;

import org.apache.commons.cli.MissingOptionException;
import org.apache.commons.cli.Option;
import org.apache.commons.cli.Options;
import org.apache.commons.cli.Parser;
import org.junit.Test;

public class ParserLLMTest {

    @Test
    public void testCheckRequiredOptions() {
        Options options = new Options();
        options.addOption(new Option("a", "alpha", true, "alpha"));
        options.addOption(new Option("b", "beta", true, "beta"));
        options.addOption(new Option("c", "charlie", true, "charlie"));
        options.addOption(new Option("d", "delta", true, "delta"));
        options.addOption(new Option("e", "echo", true, "echo"));
        options.addOption(new Option("f", "foxtrot", true, "foxtrot"));
        options.addOption(new Option("g", "golf", true, "golf"));
        options.addOption(new Option("h", "hotel", true, "hotel"));
        options.addOption(new Option("i", "india", true, "india"));
        options.addOption(new Option("j", "juliet", true, "juliet"));
        options.addOption(new Option("k", "kilo", true, "kilo"));
        options.addOption(new Option("l", "lima", true, "lima"));
        options.addOption(new Option("m", "mike", true, "mike"));
        options.addOption(new Option("n", "november", true, "november"));
        options.addOption(new Option("o", "oscar", true, "oscar"));
        options.addOption(new Option("p", "papa", true, "papa"));
        options.addOption(new Option("q", "quebec", true, "quebec"));
        options.addOption(new Option("r", "romeo", true, "romeo"));
        options.addOption(new Option("s", "sierra", true, "sierra"));
        options.addOption(new Option("t", "tango", true, "tango"));
        options.addOption(new Option("u", "uniform", true, "uniform"));
        options.addOption(new Option("v", "victor", true, "victor"));
        options.addOption(new Option("w", "whiskey", true, "whiskey"));
        options.addOption(new Option("x", "xray", true, "xray"));
        options.addOption(new Option("y", "yankee", true, "yankee"));
        options.addOption(new Option("z", "zulu", true, "zulu"));

        Parser parser = new Parser();
        parser.setOptions(options);

        String[] args = { "-a", "alpha", "-c", "charlie", "-e", "echo", "-g", "golf", "-i", "india", "-k", "kilo", "-m", "mike", "-o", "oscar", "-q", "quebec", "-s", "sierra", "-u", "uniform", "-w", "whiskey", "-y", "yankee" };
        try {
            parser.parse(args);
        } catch (MissingOptionException e) {
            fail("ParserLLMTest.testCheckRequiredOptions() failed with " + e.getMessage());
        }

        args = new String[0];
        try {
            parser.parse(args);
            fail("ParserLLMTest.testCheckRequiredOptions() expected a MissingOptionException");
        } catch (MissingOptionException e) {
            assertNotNull(e);
            assertEquals("Missing required option: h", e.getMessage());
        }

        args = new String[] { "-h", "hotel", "-j", "juliet", "-l", "lima", "-n", "november", "-p", "papa", "-r", "romeo", "-t", "tango", "-v", "victor", "-x", "xray", "-z", "zulu" };
        try {
            parser.parse(args);
        } catch (MissingOptionException e) {
            fail("ParserLLMTest.testCheckRequiredOptions() failed with " + e.getMessage());
        }

        args = new String[] { "-a", "alpha", "-c", "charlie", "-e", "echo", "-g", "golf", "-i", "india", "-k", "kilo", "-m", "mike", "-o", "oscar", "-q", "quebec", "-s", "sierra", "-u", "uniform", "-w", "whiskey", "-y", "yankee", "-z", "zulu" };
        try {
            parser.parse(args);
            fail("ParserLLMTest.testCheckRequiredOptions() expected a MissingOptionException");
        } catch (MissingOptionException e) {
            assertNotNull(e);
            assertTrue(e.getMessage().startsWith("Missing required option"));
        }
    }
}
