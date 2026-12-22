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
        formatter.renderWrappedText(sb, 50, 8, "This is a single line of text.");
        assertEquals("This is a single line of text.", sb.toString());
    }

    @Test
    public void testRenderWrappedText_MultiLine() {
        StringBuffer sb = new StringBuffer();
        formatter.renderWrappedText(sb, 20, 8, "This is a multi-line\ntext example.");
        assertEquals("This is a\nmulti-line\ntext example.", sb.toString());
    }

    @Test
    public void testRenderWrappedText_TextTooLongForLine() {
        StringBuffer sb = new StringBuffer();
        try {
            formatter.renderWrappedText(sb, 10, 8, "Thisisaverylongwordthatwillcauseanexception");
            assertTrue(false); // Should not reach here
        } catch (RuntimeException e) {
            assertEquals("Text too long for line - throwing exception to avoid infinite loop [CLI-162]: Thisisaverylongwordthatwillcauseanexception", e.getMessage());
        }
    }

    @Test
    public void testRenderWrappedText_LeadingWhitespace() {
        StringBuffer sb = new StringBuffer();
        formatter.renderWrappedText(sb, 20, 8, "   Leading whitespace should be trimmed.");
        assertEquals("Leading whitespace should be trimmed.", sb.toString());
    }

    @Test
    public void testRenderWrappedText_TrailingWhitespace() {
        StringBuffer sb = new StringBuffer();
        formatter.renderWrappedText(sb, 20, 8, "Trailing whitespace should be trimmed.   ");
        assertEquals("Trailing whitespace should be trimmed.", sb.toString());
    }

    @Test
    public void testRenderWrappedText_EmptyString() {
        StringBuffer sb = new StringBuffer();
        formatter.renderWrappedText(sb, 20, 8, "");
        assertEquals("", sb.toString());
    }

    @Test
    public void testRenderWrappedText_NullString() {
        StringBuffer sb = new StringBuffer();
        formatter.renderWrappedText(sb, 20, 8, null);
        assertNull(sb.toString());
    }
}
