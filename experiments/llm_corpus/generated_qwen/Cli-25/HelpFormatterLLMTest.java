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
        formatter.renderWrappedText(sb, 80, 20, "This is a single line of text.");
        assertEquals("This is a single line of text.", sb.toString());
    }

    @Test
    public void testRenderWrappedText_MultiLine() {
        StringBuffer sb = new StringBuffer();
        formatter.renderWrappedText(sb, 20, 20, "This is a long line of text that should be wrapped at the specified width.");
        assertTrue(sb.toString().contains("\n"));
    }

    @Test
    public void testRenderWrappedText_TabStop() {
        StringBuffer sb = new StringBuffer();
        formatter.renderWrappedText(sb, 20, 30, "This is a long line of text that should be wrapped at the specified width.");
        assertTrue(sb.toString().startsWith("   "));
    }

    @Test
    public void testRenderWrappedText_NoWrap() {
        StringBuffer sb = new StringBuffer();
        formatter.renderWrappedText(sb, 100, 20, "This is a short line of text.");
        assertEquals("This is a short line of text.", sb.toString());
    }

    @Test
    public void testRenderWrappedText_EmptyString() {
        StringBuffer sb = new StringBuffer();
        formatter.renderWrappedText(sb, 20, 20, "");
        assertEquals("", sb.toString());
    }

    @Test
    public void testRenderWrappedText_Whitespace() {
        StringBuffer sb = new StringBuffer();
        formatter.renderWrappedText(sb, 20, 20, "   ");
        assertEquals("   ", sb.toString());
    }

    @Test
    public void testRenderWrappedText_LongWord() {
        StringBuffer sb = new StringBuffer();
        formatter.renderWrappedText(sb, 20, 20, "Thisisaverylongwordthatshouldbewrapped.");
        assertTrue(sb.toString().contains("\n"));
    }

    @Test
    public void testRenderWrappedText_NextLineTabStopGreaterThanWidth() {
        StringBuffer sb = new StringBuffer();
        formatter.renderWrappedText(sb, 20, 50, "This is a long line of text that should be wrapped at the specified width.");
        assertTrue(sb.toString().startsWith("   "));
    }
}
