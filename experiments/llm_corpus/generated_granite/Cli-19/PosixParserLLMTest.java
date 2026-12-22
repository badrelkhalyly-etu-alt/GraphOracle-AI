package org.apache.commons.cli;

import org.junit.Test;
import static org.junit.Assert.*;

public class PosixParserLLMTest {

    @Test
    public void testProcessOptionToken_OptionExists() {
        PosixParser parser = new PosixParser();
        Option option = new Option("o", "option", false, "option description");
        Options options = new Options();
        options.addOption(option);
        String token = "o";
        boolean stopAtNonOption = false;

        parser.processOptionToken(token, stopAtNonOption);

        assertEquals(option, parser.currentOption);
        assertEquals(1, parser.tokens.size());
        assertEquals(token, parser.tokens.get(0));
    }

    @Test
    public void testProcessOptionToken_OptionDoesNotExist_StopAtNonOption() {
        PosixParser parser = new PosixParser();
        Options options = new Options();
        String token = "o";
        boolean stopAtNonOption = true;

        parser.processOptionToken(token, stopAtNonOption);

        assertNull(parser.currentOption);
        assertTrue(parser.eatTheRest);
        assertEquals(1, parser.tokens.size());
        assertEquals(token, parser.tokens.get(0));
    }
}
