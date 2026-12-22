package org.apache.commons.cli;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertTrue;

import java.util.ArrayList;
import java.util.List;

import org.apache.commons.cli.Option;
import org.apache.commons.cli.Options;
import org.junit.Test;

public class GnuParserLLMTest {

    @Test
    public void testFlatten() {
        Options options = new Options();
        options.addOption(new Option("D", "define", true, "define a property"));
        options.addOption(new Option("f", "file", true, "use file"));
        options.addOption(new Option("p", "properties-file", true, "use properties file"));

        String[] arguments = { "-Dfoo=bar", "-D", "foo=bar", "-Dfoo=bar", "-f", "file", "arg1", "--", "-D", "foo=bar" };
        String[] expected = { "-Dfoo=bar", "-Dfoo=bar", "-Dfoo=bar", "-f", "file", "arg1", "--", "-D", "foo=bar" };
        String[] actual = GnuParser.flatten(options, arguments, false);
        assertEquals(expected.length, actual.length);
        for (int i = 0; i < expected.length; i++) {
            assertEquals(expected[i], actual[i]);
        }
    }

    @Test
    public void testFlattenWithStopAtNonOption() {
        Options options = new Options();
        options.addOption(new Option("D", "define", true, "define a property"));
        options.addOption(new Option("f", "file", true, "use file"));
        options.addOption(new Option("p", "properties-file", true, "use properties file"));

        String[] arguments = { "-Dfoo=bar", "-D", "foo=bar", "-Dfoo=bar", "-f", "file", "arg1", "--", "-D", "foo=bar" };
        String[] expected = { "-Dfoo=bar", "-Dfoo=bar", "-Dfoo=bar", "-f", "file" };
        String[] actual = GnuParser.flatten(options, arguments, true);
        assertEquals(expected.length, actual.length);
        for (int i = 0; i < expected.length; i++) {
            assertEquals(expected[i], actual[i]);
        }
    }
}
