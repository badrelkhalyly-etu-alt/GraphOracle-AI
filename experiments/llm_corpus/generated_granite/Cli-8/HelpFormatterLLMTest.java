package org.apache.commons.cli;

import static org.junit.Assert.assertEquals;

import java.io.ByteArrayOutputStream;
import java.io.PrintStream;

import org.junit.Test;

public class HelpFormatterLLMTest {

    @Test
    public void testRenderWrappedText() {
        HelpFormatter formatter = new HelpFormatter();
        StringBuffer sb = new StringBuffer();
        String text = "This is a long text that needs to be wrapped.";
        int width = 20;
        int nextLineTabStop = 5;

        formatter.renderWrappedText(sb, width, nextLineTabStop, text);

        String expected = "This is a long text\n" +
                "that needs to be\n" +
                "wrapped.";

        assertEquals(expected, sb.toString());
    }
}
