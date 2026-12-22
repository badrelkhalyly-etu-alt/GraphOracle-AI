package org.apache.commons.cli;

import static org.junit.Assert.*;
import java.util.ArrayList;
import java.util.List;
import org.junit.Before;
import org.junit.Test;

public class PosixParserLLMTest {

    private PosixParser parser;
    private Options options;
    private List<String> tokens;

    @Before
    public void setUp() {
        parser = new PosixParser();
        options = new Options();
        tokens = new ArrayList<>();
    }

    @Test
    public void testBurstTokenWithExistingOptionAndArgument() {
        options.addOption("a", "optionA", true, "Description A");
        parser.burstToken("-avalue", false);
        assertEquals(2, tokens.size());
        assertEquals("-a", tokens.get(0));
        assertEquals("value", tokens.get(1));
    }

    @Test
    public void testBurstTokenWithExistingOptionNoArgument() {
        options.addOption("b", "optionB", false, "Description B");
        parser.burstToken("-b", false);
        assertEquals(1, tokens.size());
        assertEquals("-b", tokens.get(0));
    }

    @Test
    public void testBurstTokenWithNonExistingOptionStopAtNonOption() {
        parser.burstToken("-cvalue", true);
        assertEquals(3, tokens.size());
        assertEquals("--", tokens.get(0));
        assertEquals("-cvalue", tokens.get(1));
    }

    @Test
    public void testBurstTokenWithNonExistingOptionDontStopAtNonOption() {
        parser.burstToken("-cvalue", false);
        assertEquals(1, tokens.size());
        assertEquals("-cvalue", tokens.get(0));
    }

    @Test
    public void testBurstTokenWithMultipleOptions() {
        options.addOption("d", "optionD", true, "Description D");
        options.addOption("e", "optionE", false, "Description E");
        parser.burstToken("-de", false);
        assertEquals(3, tokens.size());
        assertEquals("-d", tokens.get(0));
        assertEquals("-e", tokens.get(1));
    }

    @Test
    public void testBurstTokenWithEmptyString() {
        parser.burstToken("", false);
        assertTrue(tokens.isEmpty());
    }

    @Test
    public void testBurstTokenWithSingleDash() {
        parser.burstToken("-", false);
        assertTrue(tokens.isEmpty());
    }

    @Test
    public void testBurstTokenWithTwoDashes() {
        parser.burstToken("--", false);
        assertTrue(tokens.isEmpty());
    }
}
