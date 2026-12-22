package org.apache.commons.cli;

import org.apache.commons.cli.HelpFormatter;
import org.junit.Test;
import static org.junit.Assert.*;

public class HelpFormatterLLMTest {

    @Test
    public void testRenderWrappedText() {
        HelpFormatter helpFormatter = new HelpFormatter();
        StringBuffer sb = new StringBuffer();
        int width = 50;
        int nextLineTabStop = 10;
        String text = "This is a long text that needs to be wrapped.";

        StringBuffer expectedSb = new StringBuffer();
        expectedSb.append("This is a long text that needs to be wrapped.");

        StringBuffer actualSb = helpFormatter.renderWrappedText(sb, width, nextLineTabStop, text);

        assertEquals(expectedSb.toString(), actualSb.toString());
    }

    @Test(expected = RuntimeException.class)
    public void testRenderWrappedText_ThrowsException_WhenTextIsTooLong() {
        HelpFormatter helpFormatter = new HelpFormatter();
        StringBuffer sb = new StringBuffer();
        int width = 5;
        int nextLineTabStop = 10;
        String text = "This is a long text that needs to be wrapped.";

        helpFormatter.renderWrappedText(sb, width, nextLineTabStop, text);
    }
}
