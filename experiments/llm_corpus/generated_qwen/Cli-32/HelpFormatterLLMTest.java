package org.apache.commons.cli;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertTrue;
import static org.junit.Assert.assertFalse;

import org.junit.Test;

public class HelpFormatterLLMTest {

    private HelpFormatter formatter = new HelpFormatter();

    @Test
    public void testFindWrapPosWithNewLine() {
        String text = "This is a long line\nthat should not be wrapped.";
        assertEquals(20, formatter.findWrapPos(text, 20, 0));
    }

    @Test
    public void testFindWrapPosWithTab() {
        String text = "This is a long line\tthat should not be wrapped.";
        assertEquals(20, formatter.findWrapPos(text, 20, 0));
    }

    @Test
    public void testFindWrapPosAtEndOfText() {
        String text = "This is a short line";
        assertEquals(-1, formatter.findWrapPos(text, 30, 0));
    }

    @Test
    public void testFindWrapPosNoWhitespace() {
        String text = "Thisisalonglinethatshouldnotbewrapped.";
        assertEquals(20, formatter.findWrapPos(text, 20, 0));
    }

    @Test
    public void testFindWrapPosWithSpace() {
        String text = "This is a long line that should not be wrapped.";
        assertEquals(20, formatter.findWrapPos(text, 20, 0));
    }

    @Test
    public void testFindWrapPosWithLeadingSpaces() {
        String text = "   This is a long line that should not be wrapped.";
        assertEquals(20, formatter.findWrapPos(text, 20, 3));
    }

    @Test
    public void testFindWrapPosWithTrailingSpaces() {
        String text = "This is a long line that should not be wrapped.   ";
        assertEquals(20, formatter.findWrapPos(text, 20, 0));
    }

    @Test
    public void testFindWrapPosWithMultipleWhitespaces() {
        String text = "This is a long line   that should not be wrapped.";
        assertEquals(20, formatter.findWrapPos(text, 20, 0));
    }

    @Test
    public void testFindWrapPosWithCarriageReturn() {
        String text = "This is a long line\rthat should not be wrapped.";
        assertEquals(20, formatter.findWrapPos(text, 20, 0));
    }

    @Test
    public void testFindWrapPosWithMixedCharacters() {
        String text = "This is a long line\twith mixed characters\nand spaces.";
        assertEquals(20, formatter.findWrapPos(text, 20, 0));
    }
}
