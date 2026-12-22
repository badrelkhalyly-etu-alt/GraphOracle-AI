package org.apache.commons.cli;

import static org.junit.Assert.*;
import java.util.Iterator;
import org.junit.Before;
import org.junit.Test;

public class ParserLLMTest {

    private Parser parser;
    private Option optionA;
    private Option optionB;
    private OptionGroup group;

    @Before
    public void setUp() {
        parser = new Parser();
        optionA = new Option("a", "option A");
        optionB = new Option("b", "option B");
        group = new OptionGroup();
        group.addOption(optionA);
        group.addOption(optionB);
    }

    @Test(expected = MissingOptionException.class)
    public void testCheckRequiredOptions_WithMissingRequiredOption() throws Exception {
        parser.setOptions(new Option[]{});
        parser.checkRequiredOptions();
    }

    @Test
    public void testCheckRequiredOptions_WithAllRequiredOptionsPresent() throws Exception {
        parser.setOptions(new Option[]{optionA, optionB});
        try {
            parser.checkRequiredOptions();
        } catch (MissingOptionException e) {
            fail("Expected no exception to be thrown");
        }
    }

    @Test(expected = MissingOptionException.class)
    public void testCheckRequiredOptions_WithOneRequiredOptionMissing() throws Exception {
        parser.setOptions(new Option[]{optionA});
        parser.checkRequiredOptions();
    }

    @Test(expected = MissingOptionException.class)
    public void testCheckRequiredOptions_WithOptionInGroupMissing() throws Exception {
        parser.setOptions(new Option[]{optionB});
        parser.checkRequiredOptions();
    }

    @Test(expected = MissingOptionException.class)
    public void testCheckRequiredOptions_WithNoOptionsSet() throws Exception {
        parser.setOptions(null);
        parser.checkRequiredOptions();
    }
}
