package org.apache.commons.cli;

import static org.junit.Assert.*;
import java.util.Arrays;
import org.junit.Before;
import org.junit.Test;

public class GnuParserLLMTest {

    private GnuParser parser;
    private Options options;

    @Before
    public void setUp() {
        parser = new GnuParser();
        options = new Options();
        options.addOption("a", "optionA", false, "Description A");
        options.addOption("b", "optionB", false, "Description B");
        options.addOption("D", "optionD", false, "Description D");
    }

    @Test
    public void testFlattenWithSingleDash() {
        String[] args = {"-"};
        String[] result = parser.flatten(options, args, false);
        assertEquals(1, result.length);
        assertEquals("-", result[0]);
    }

    @Test
    public void testFlattenWithDoubleDash() {
        String[] args = {"--"};
        String[] result = parser.flatten(options, args, false);
        assertEquals(1, result.length);
        assertEquals("--", result[0]);
    }

    @Test
    public void testFlattenWithValidOption() {
        String[] args = {"-a"};
        String[] result = parser.flatten(options, args, false);
        assertEquals(1, result.length);
        assertEquals("-a", result[0]);
    }

    @Test
    public void testFlattenWithInvalidOption() {
        String[] args = {"-c"};
        String[] result = parser.flatten(options, args, false);
        assertEquals(1, result.length);
        assertEquals("-c", result[0]);
    }

    @Test
    public void testFlattenWithPartialOption() {
        String[] args = {"-ab"};
        String[] result = parser.flatten(options, args, false);
        assertEquals(2, result.length);
        assertEquals("-a", result[0]);
        assertEquals("-b", result[1]);
    }

    @Test
    public void testFlattenWithPropertiesOption() {
        String[] args = {"-Dkey=value"};
        String[] result = parser.flatten(options, args, false);
        assertEquals(2, result.length);
        assertEquals("-D", result[0]);
        assertEquals("key=value", result[1]);
    }

    @Test
    public void testFlattenStopAtNonOption() {
        String[] args = {"-a", "non-option", "-b"};
        String[] result = parser.flatten(options, args, true);
        assertEquals(3, result.length);
        assertEquals("-a", result[0]);
        assertEquals("non-option", result[1]);
        assertEquals("-b", result[2]);
    }

    @Test
    public void testFlattenContinueAfterNonOption() {
        String[] args = {"-a", "non-option", "-b"};
        String[] result = parser.flatten(options, args, false);
        assertEquals(5, result.length);
        assertEquals("-a", result[0]);
        assertEquals("non-option", result[1]);
        assertEquals("-b", result[2]);
        assertEquals("non-option", result[3]);
        assertEquals("-b", result[4]);
    }
}
