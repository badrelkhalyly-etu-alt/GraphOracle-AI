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
        assertTrue(tokens.contains("-a"));
        assertTrue(tokens.contains("-b"));
        assertTrue(tokens.contains("-c"));
    }

    @Test
    public void testBurstToken_stopAtNonOption_false() {
        // arrange
        String token = "-abc";
        boolean stopAtNonOption = false;

        // act
        posixParser.burstToken(token, stopAtNonOption);

        // assert
        assertEquals(1, tokens.size());
        assertTrue(tokens.contains(token));
    }

    @Test
    public void testBurstToken_stopAtNonOption_true_withOptionArg() {
        // arrange
        String token = "-abc";
        boolean stopAtNonOption = true;
        Option option = new Option("a", "arg", true, "arg");
        options.addOption(option);

        // act
        posixParser.burstToken(token, stopAtNonOption);

        // assert
        assertEquals(4, tokens.size());
        assertTrue(tokens.contains("-a"));
        assertTrue(tokens.contains("arg"));
        assertTrue(tokens.contains("-b"));
        assertTrue(tokens.contains("-c"));
    }

    @Test
    public void testBurstToken_stopAtNonOption_false_withOptionArg() {
        // arrange
        String token = "-abc";
        boolean stopAtNonOption = false;
        Option option = new Option("a", "arg", true, "arg");
        options.addOption(option);

        // act
        posixParser.burstToken(token, stopAtNonOption);

        // assert
        assertEquals(2, tokens.size());
        assertTrue(tokens.contains("-a"));
        assertTrue(tokens.contains("arg"));
    }

    @Test
    public void testBurstToken_stopAtNonOption_true_withOptionNoArg() {
        // arrange
        String token = "-abc";
        boolean stopAtNonOption = true;
        Option option = new Option("a", "noarg", false, "noarg");
        options.addOption(option);

        // act
        posixParser.burstToken(token, stopAtNonOption);

        // assert
        assertEquals(3, tokens.size());
        assertTrue(tokens.contains("-a"));
        assertTrue(tokens.contains("-b"));
        assertTrue(tokens.contains("-c"));
    }

    @Test
    public void testBurstToken_stopAtNonOption_false_withOptionNoArg() {
        // arrange
        String token = "-abc";
        boolean stopAtNonOption = false;
        Option option = new Option("a", "noarg", false, "noarg");
        options.addOption(option);

        // act
        posixParser.burstToken(token, stopAtNonOption);

        // assert
        assertEquals(1, tokens.size());
        assertTrue(tokens.contains(token));
    }

    @Test
    public void testBurstToken_stopAtNonOption_true_withOptionNoArg_andOptionArg() {
        // arrange
        String token = "-abc";
        boolean stopAtNonOption = true;
        Option option1 = new Option("a", "noarg", false, "noarg");
        Option option2 = new Option("b", "arg", true, "arg");
        options.addOption(option1);
        options.addOption(option2);

        // act
        posixParser.burstToken(token, stopAtNonOption);

        // assert
        assertEquals(4, tokens.size());
        assertTrue(tokens.contains("-a"));
        assertTrue(tokens.contains("arg"));
        assertTrue(tokens.contains("-b"));
        assertTrue(tokens.contains("-c"));
    }

    @Test
    public void testBurstToken_stopAtNonOption_false_withOptionNoArg_andOptionArg() {
        // arrange
        String token = "-abc";
        boolean stopAtNonOption = false;
        Option option1 = new Option("a", "noarg", false, "noarg");
        Option option2 = new Option("b", "arg", true, "arg");
        options.addOption(option1);
        options.addOption(option2);

        // act
        posixParser.burstToken(token, stopAtNonOption);

        // assert
        assertEquals(2, tokens.size());
        assertTrue(tokens.contains("-a"));
        assertTrue(tokens.contains("arg"));
    }
}
