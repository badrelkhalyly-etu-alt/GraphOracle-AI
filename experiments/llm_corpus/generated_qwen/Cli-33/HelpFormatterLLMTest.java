package org.apache.commons.cli;

import java.io.ByteArrayOutputStream;
import java.io.PrintWriter;
import org.junit.Before;
import org.junit.Test;
import static org.junit.Assert.*;

public class HelpFormatterLLMTest {

    private HelpFormatter formatter;

    @Before
    public void setUp() {
        formatter = new HelpFormatter();
    }

    @Test
    public void testPrintWrappedWithWidthLessThanLength() {
        ByteArrayOutputStream outputStream = new ByteArrayOutputStream();
        PrintWriter writer = new PrintWriter(outputStream);

        String text = "This is a long text that should be wrapped.";
        formatter.printWrapped(writer, 10, 20, text);

        String result = outputStream.toString();
        assertTrue("The text should be wrapped", result.contains("\n"));
        assertEquals("The text should start at the correct position", "This is\na long\ntext that\nshould be\nwrapped.", result.trim());
    }

    @Test
    public void testPrintWrappedWithWidthEqualToLength() {
        ByteArrayOutputStream outputStream = new ByteArrayOutputStream();
        PrintWriter writer = new PrintWriter(outputStream);

        String text = "This is a long text that should be wrapped.";
        formatter.printWrapped(writer, text.length(), 20, text);

        String result = outputStream.toString();
        assertFalse("The text should not be wrapped", result.contains("\n"));
        assertEquals("The text should not be modified", text, result.trim());
    }

    @Test
    public void testPrintWrappedWithWidthGreaterThanLength() {
        ByteArrayOutputStream outputStream = new ByteArrayOutputStream();
        PrintWriter writer = new PrintWriter(outputStream);

        String text = "This is a short text.";
        formatter.printWrapped(writer, 50, 20, text);

        String result = outputStream.toString();
        assertFalse("The text should not be wrapped", result.contains("\n"));
        assertEquals("The text should not be modified", text, result.trim());
    }

    @Test
    public void testPrintWrappedWithNextLineTabStop() {
        ByteArrayOutputStream outputStream = new ByteArrayOutputStream();
        PrintWriter writer = new PrintWriter(outputStream);

        String text = "This is a long text that should be wrapped.";
        formatter.printWrapped(writer, 10, 20, text);

        String result = outputStream.toString();
        assertTrue("The text should be wrapped", result.contains("\n"));
        assertTrue("The text should align with the next line tab stop", result.startsWith("This is\na long\ntext that\nshould be\nwrapped."));
    }
}
