package org.apache.commons.cli;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertTrue;

import java.util.Arrays;

import org.junit.Before;
import org.junit.Test;

public class HelpFormatterLLMTest {

    private HelpFormatter formatter;

    @Before
    public void setUp() {
        formatter = new HelpFormatter();
    }

    @Test
    public void testRenderWrappedText_SingleLine() {
        StringBuffer sb = new StringBuffer();
        formatter.renderWrappedText(sb, 50, 20, "This is a single line of text.");
        assertEquals("This is a single line of text.", sb.toString());
    }

    @Test
    public void testRenderWrappedText_MultiLine() {
        StringBuffer sb = new StringBuffer();
        formatter.renderWrappedText(sb, 20, 20, "This is a long line of text that should be wrapped at the specified width.");
        assertEquals("This is a long line\nof text that should be\nwrapped at the specified\nwidth.", sb.toString());
    }

    @Test
    public void testRenderWrappedText_ExactWidth() {
        StringBuffer sb = new StringBuffer();
        formatter.renderWrappedText(sb, 30, 20, "This is exactly thirty characters wide.");
        assertEquals("This is exactly thirty\ncharacters wide.", sb.toString());
    }

    @Test
    public void testRenderWrappedText_NextLineTabStop() {
        StringBuffer sb = new StringBuffer();
        formatter.renderWrappedText(sb, 20, 30, "This is a long line of text that should be wrapped at the specified width.");
        assertEquals("This is a long line\nof text that should be\nwrapped at the specified\nwidth.", sb.toString());
    }

    @Test(expected = IllegalStateException.class)
    public void testRenderWrappedText_TotalWidthLessThanArgumentAndIndent() {
        formatter.renderWrappedText(new StringBuffer(), 5, 10, "This is too long for the given width and indent.");
    }
}
