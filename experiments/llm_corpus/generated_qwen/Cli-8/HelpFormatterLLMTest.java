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
        assertTrue(sb.toString().contains("\n"));
    }

    @Test
    public void testRenderWrappedText_ExactWidth() {
        StringBuffer sb = new StringBuffer();
        formatter.renderWrappedText(sb, 30, 20, "This is exactly thirty characters wide.");
        assertTrue(sb.toString().contains("\n"));
    }

    @Test
    public void testRenderWrappedText_NoWrap() {
        StringBuffer sb = new StringBuffer();
        formatter.renderWrappedText(sb, 100, 20, "Short text does not need wrapping.");
        assertEquals("Short text does not need wrapping.", sb.toString());
    }

    @Test
    public void testRenderWrappedText_TabPadding() {
        StringBuffer sb = new StringBuffer();
        formatter.renderWrappedText(sb, 20, 20, "First line.\nSecond line.");
        assertTrue(sb.toString().startsWith("First line.\n  Second line."));
    }
}
