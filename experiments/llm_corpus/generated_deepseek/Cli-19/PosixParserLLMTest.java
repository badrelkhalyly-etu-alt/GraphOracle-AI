package org.apache.commons.cli;

import org.apache.commons.cli.*;
import org.junit.Test;
import org.junit.Assert;

import java.util.ArrayList;
import java.util.List;

public class PosixParserLLMTest {

    @Test
    public void testProcessOptionToken_OptionExists() {
        // Arrange
        PosixParser parser = new PosixParser();
        Options options = new Options();
        options.addOption("testOption", false, "Test option");
        parser.setOptions(options);
        List<String> tokens = new ArrayList<>();
        boolean stopAtNonOption = false;
        String token = "testOption";

        // Act
        parser.processOptionToken(token, stopAtNonOption);

        // Assert
        Assert.assertEquals(1, tokens.size());
        Assert.assertEquals(token, tokens.get(0));
        Assert.assertNotNull(parser.getCurrentOption());
        Assert.assertEquals(token, parser.getCurrentOption().getOpt());
    }

    @Test
    public void testProcessOptionToken_OptionDoesNotExist_StopAtNonOption() {
        // Arrange
        PosixParser parser = new PosixParser();
        Options options = new Options();
        options.addOption("testOption", false, "Test option");
        parser.setOptions(options);
        List<String> tokens = new ArrayList<>();
        boolean stopAtNonOption = true;
        String token = "nonExistentOption";

        // Act
        parser.processOptionToken(token, stopAtNonOption);

        // Assert
        Assert.assertEquals(1, tokens.size());
        Assert.assertEquals(token, tokens.get(0));
        Assert.assertNull(parser.getCurrentOption());
    }

    @Test
    public void testProcessOptionToken_OptionDoesNotExist_DontStopAtNonOption() {
        // Arrange
        PosixParser parser = new PosixParser();
        Options options = new Options();
        options.addOption("testOption", false, "Test option");
        parser.setOptions(options);
        List<String> tokens = new ArrayList<>();
        boolean stopAtNonOption = false;
        String token = "nonExistentOption";

        // Act
        parser.processOptionToken(token, stopAtNonOption);

        // Assert
        Assert.assertEquals(1, tokens.size());
        Assert.assertEquals(token, tokens.get(0));
        Assert.assertNull(parser.getCurrentOption());
    }
}
