package org.apache.commons.cli;

import static org.junit.Assert.*;
import java.util.ArrayList;
import java.util.List;
import org.junit.Before;
import org.junit.Test;

public class PosixParserLLMTest {

    private PosixParser parser;
    private List<String> tokens;
    private Options options;

    @Before
    public void setUp() {
        parser = new PosixParser();
        tokens = new ArrayList<>();
        options = new Options();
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
    public void testBurstTokenWithNonExistingOptionAndStopAtNonOption() {
        parser.burstToken("-xvalue", true);
        assertEquals(3, tokens.size());
        assertEquals("--", tokens.get(0));
        assertEquals("-xvalue", tokens.get(1));
    }

    @Test
    public void testBurstTokenWithNonExistingOptionAndNoStopAtNonOption() {
        parser.burstToken("-xvalue", false);
        assertEquals(2, tokens.size());
        assertEquals("-x", tokens.get(0));
        assertEquals("value", tokens.get(1));
    }

    @Test
    public void testBurstTokenWithMultipleOptions() {
        options.addOption("a", "optionA", false, "Description A");
        options.addOption("b", "optionB", false, "Description B");
        parser.burstToken("-ab", false);
        assertEquals(2, tokens.size());
        assertEquals("-a", tokens.get(0));
        assertEquals("-b", tokens.get(1));
    }

    @Test
    public void testBurstTokenWithSingleCharacterOption() {
        options.addOption("a", "optionA", false, "Description A");
        parser.burstToken("-a", false);
        assertEquals(1, tokens.size());
        assertEquals("-a", tokens.get(0));
    }

    @Test
    public void testBurstTokenWithEmptyString() {
        parser.burstToken("", false);
        assertTrue(tokens.isEmpty());
    }

    @Test
    public void testBurstTokenWithLeadingDash() {
        parser.burstToken("-", false);
        assertTrue(tokens.isEmpty());
    }

    @Test
    public void testBurstTokenWithNonOptionCharacter() {
        parser.burstToken("-x", false);
        assertEquals(1, tokens.size());
        assertEquals("-x", tokens.get(0));
    }
}
