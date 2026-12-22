package org.apache.commons.cli;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertTrue;

import org.apache.commons.cli.Option;
import org.apache.commons.cli.Options;
import org.junit.Before;
import org.junit.Test;

public class PosixParserLLMTest {

    private Options options;
    private PosixParser posixParser;

    @Before
    public void setUp() {
        options = new Options();
        posixParser = new PosixParser();
    }

    @Test
    public void testBurstToken_stopAtNonOption_true() {
        // arrange
        String token = "-abc";
        boolean stopAtNonOption = true;

        // act
        posixParser.burstToken(token, stopAtNonOption);

        // assert
        assertEquals(3, tokens.size());
        assertEquals("-a", tokens.get(0));
        assertEquals("-b", tokens.get(1));
        assertEquals("-c", tokens.get(2));
    }

    @Test
    public void testBurstToken_stopAtNonOption_false() {
        // arrange
        String token = "-abc";
        boolean stopAtNonOption = false;

        // act
        posixParser.burstToken(token, stopAtNonOption);

        // assert
        assertEquals(2, tokens.size());
        assertEquals("-a", tokens.get(0));
        assertEquals("bc", tokens.get(1));
    }

    @Test
    public void testBurstToken_hasOption_true() {
        // arrange
        String token = "-abc";
        boolean stopAtNonOption = false;
        Option option = new Option("a", "alpha", false, "alpha");
        options.addOption(option);

        // act
        posixParser.burstToken(token, stopAtNonOption);

        // assert
        assertEquals(2, tokens.size());
        assertEquals("-a", tokens.get(0));
        assertEquals("bc", tokens.get(1));
    }

    @Test
    public void testBurstToken_hasOption_false() {
        // arrange
        String token = "-abc";
        boolean stopAtNonOption = false;

        // act
        posixParser.burstToken(token, stopAtNonOption);

        // assert
        assertEquals(2, tokens.size());
        assertEquals("-a", tokens.get(0));
        assertEquals("bc", tokens.get(1));
    }

    @Test
    public void testBurstToken_hasOption_true_hasArg_true() {
        // arrange
        String token = "-abc";
        boolean stopAtNonOption = false;
        Option option = new Option("a", "alpha", true, "alpha");
        options.addOption(option);

        // act
        posixParser.burstToken(token, stopAtNonOption);

        // assert
        assertEquals(3, tokens.size());
        assertEquals("-a", tokens.get(0));
        assertEquals("b", tokens.get(1));
        assertEquals("c", tokens.get(2));
    }

    @Test
    public void testBurstToken_hasOption_false_hasArg_true() {
        // arrange
        String token = "-abc";
        boolean stopAtNonOption = false;

        // act
        posixParser.burstToken(token, stopAtNonOption);

        // assert
        assertEquals(2, tokens.size());
        assertEquals("-a", tokens.get(0));
        assertEquals("bc", tokens.get(1));
    }

    @Test
    public void testBurstToken_hasOption_true_hasArg_false() {
        // arrange
        String token = "-abc";
        boolean stopAtNonOption = false;
        Option option = new Option("a", "alpha", false, "alpha");
        options.addOption(option);

        // act
        posixParser.burstToken(token, stopAtNonOption);

        // assert
        assertEquals(2, tokens.size());
        assertEquals("-a", tokens.get(0));
        assertEquals("bc", tokens.get(1));
    }

    @Test
    public void testBurstToken_hasOption_false_hasArg_false() {
        // arrange
        String token = "-abc";
        boolean stopAtNonOption = false;

        // act
        posixParser.burstToken(token, stopAtNonOption);

        // assert
        assertEquals(2, tokens.size());
        assertEquals("-a", tokens.get(0));
        assertEquals("bc", tokens.get(1));
    }
}
