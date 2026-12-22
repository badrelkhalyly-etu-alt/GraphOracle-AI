package org.apache.commons.cli;

import static org.junit.Assert.*;
import java.util.Arrays;
import java.util.Iterator;
import org.junit.Before;
import org.junit.Test;

public class PosixParserLLMTest {

    private PosixParser parser;
    private Options options;

    @Before
    public void setUp() {
        parser = new PosixParser();
        options = new Options();
    }

    @Test
    public void testFlattenWithSingleHyphen() {
        String[] args = {"-"};
        String[] result = parser.flatten(options, args, false);
        assertEquals(1, result.length);
        assertEquals("-", result[0]);
    }

    @Test
    public void testFlattenWithLongOption() {
        options.addOption("f", "file", true, "file name");
        String[] args = {"--file", "example.txt"};
        String[] result = parser.flatten(options, args, false);
        assertEquals(2, result.length);
        assertEquals("--file", result[0]);
        assertEquals("example.txt", result[1]);
    }

    @Test
    public void testFlattenWithShortOption() {
        options.addOption("f", "file", true, "file name");
        String[] args = {"-f", "example.txt"};
        String[] result = parser.flatten(options, args, false);
        assertEquals(2, result.length);
        assertEquals("-f", result[0]);
        assertEquals("example.txt", result[1]);
    }

    @Test
    public void testFlattenWithBursting() {
        options.addOption("a", "alpha", false, "alpha flag");
        options.addOption("b", "beta", false, "beta flag");
        String[] args = {"-ab"};
        String[] result = parser.flatten(options, args, false);
        assertEquals(3, result.length);
        assertEquals("-a", result[0]);
        assertEquals("-b", result[1]);
    }

    @Test
    public void testFlattenWithStopAtNonOption() {
        String[] args = {"-a", "non-option", "-b"};
        String[] result = parser.flatten(options, args, true);
        assertEquals(3, result.length);
        assertEquals("-a", result[0]);
        assertEquals("non-option", result[1]);
        assertEquals("-b", result[2]);
    }

    @Test
    public void testFlattenWithInvalidOption() {
        String[] args = {"-x"};
        String[] result = parser.flatten(options, args, false);
        assertEquals(1, result.length);
        assertEquals("-x", result[0]);
    }

    @Test
    public void testFlattenWithEmptyArguments() {
        String[] args = {};
        String[] result = parser.flatten(options, args, false);
        assertTrue(result.length == 0);
    }
}
