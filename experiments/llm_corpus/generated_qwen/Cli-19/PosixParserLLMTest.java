package org.apache.commons.cli;

import static org.junit.Assert.*;
import java.util.ArrayList;
import java.util.List;
import org.junit.Before;
import org.junit.Test;

public class PosixParserLLMTest {

    private Options options;
    private PosixParser parser;
    private List<String> tokens;
    private Option currentOption;
    private boolean eatTheRest;

    @Before
    public void setUp() {
        options = new Options();
        parser = new PosixParser();
        tokens = new ArrayList<>();
        currentOption = null;
        eatTheRest = false;
    }

    @Test
    public void testProcessOptionToken_ExistingOption() {
        // Given
        String token = "a";
        Option optionA = new Option("a", "option A");
        options.addOption(optionA);

        // When
        parser.processOptionToken(token, false);

        // Then
        assertEquals(optionA, currentOption);
        assertTrue(tokens.contains(token));
        assertFalse(eatTheRest);
    }

    @Test
    public void testProcessOptionToken_NonExistingOption_StopAtNonOption() {
        // Given
        String token = "b";
        boolean stopAtNonOption = true;

        // When
        parser.processOptionToken(token, stopAtNonOption);

        // Then
        assertNull(currentOption);
        assertTrue(tokens.contains(token));
        assertTrue(eatTheRest);
    }

    @Test
    public void testProcessOptionToken_NonExistingOption_DontStopAtNonOption() {
        // Given
        String token = "c";
        boolean stopAtNonOption = false;

        // When
        parser.processOptionToken(token, stopAtNonOption);

        // Then
        assertNull(currentOption);
        assertTrue(tokens.contains(token));
        assertFalse(eatTheRest);
    }
}
