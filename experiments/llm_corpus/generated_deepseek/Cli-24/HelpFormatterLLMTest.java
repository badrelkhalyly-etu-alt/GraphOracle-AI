package org.apache.commons.cli;

import org.apache.commons.cli.HelpFormatter;
import org.junit.Test;
import static org.junit.Assert.*;

public class HelpFormatterLLMTest {

    @Test
    public void testRenderWrappedText() {
        HelpFormatter helpFormatter = new HelpFormatter();
        StringBuffer sb = new StringBuffer();
        String text = "This is a long text that needs to be wrapped.";
        int width = 10;
        int nextLineTabStop = 4;

        StringBuffer expectedSb = new StringBuffer();
        expectedSb.append("This is a").append(System.lineSeparator())
                .append(" long text").append(System.lineSeparator())
                .append(" that needs").append(System.lineSeparator())
                .append(" to be wrapped.").append(System.lineSeparator());

        StringBuffer actualSb = helpFormatter.renderWrappedText(sb, width, nextLineTabStop, text);

        assertEquals(expectedSb.toString(), actualSb.toString());
    }
}
