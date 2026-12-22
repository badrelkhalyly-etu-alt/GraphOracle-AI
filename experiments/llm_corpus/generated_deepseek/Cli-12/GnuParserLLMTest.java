package org.apache.commons.cli;

import org.apache.commons.cli.*;
import org.junit.Test;
import static org.junit.Assert.*;

public class GnuParserLLMTest {

    @Test
    public void testFlatten() {
        Options options = new Options();
        options.addOption("D", false, "Option D");
        options.addOption("foo", false, "Option foo");

        GnuParser parser = new GnuParser();
        String[] arguments = {"-Dproperty=value", "--", "-foo", "bar"};

        String[] flattened = parser.flatten(options, arguments, true);

        assertArrayEquals(new String[]{"-D", "property=value", "--", "-foo", "bar"}, flattened);

        arguments = new String[]{"-Dproperty=value", "-foobar"};
        flattened = parser.flatten(options, arguments, true);

        assertArrayEquals(new String[]{"-D", "property=value", "-foobar"}, flattened);

        arguments = new String[]{"-Dproperty=value", "--", "-foobar"};
        flattened = parser.flatten(options, arguments, true);

        assertArrayEquals(new String[]{"-D", "property=value", "--", "-foobar"}, flattened);

        arguments = new String[]{"-Dproperty=value", "-foobar"};
        flattened = parser.flatten(options, arguments, false);

        assertArrayEquals(new String[]{"-D", "property=value", "-foobar"}, flattened);
    }
}
