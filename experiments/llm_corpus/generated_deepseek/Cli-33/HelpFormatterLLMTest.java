package org.apache.commons.cli;

import org.apache.commons.cli.HelpFormatter;
import org.junit.Test;

import java.io.PrintWriter;
import java.io.StringWriter;

import static org.junit.Assert.assertEquals;

public class HelpFormatterLLMTest {

    @Test
    public void testPrintWrapped() {
        // Create a HelpFormatter instance
        HelpFormatter helpFormatter = new HelpFormatter();

        // Create a StringWriter to capture the output
        StringWriter stringWriter = new StringWriter();
        PrintWriter printWriter = new PrintWriter(stringWriter);

        // Define the input parameters
        int width = 50;
        int nextLineTabStop = 0;
        String text = "This is a test text that needs to be wrapped.";

        // Call the method to be tested
        helpFormatter.printWrapped(printWriter, width, nextLineTabStop, text);

        // Get the output
        String output = stringWriter.toString();

        // Define the expected output
        String expectedOutput = "This is a test text that needs to be\n" +
                " wrapped.\n";

        // Assert that the output is as expected
        assertEquals(expectedOutput, output);
    }
}
