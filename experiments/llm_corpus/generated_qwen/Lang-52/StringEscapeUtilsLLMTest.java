package org.apache.commons.lang;

import java.io.IOException;
import java.io.StringWriter;
import org.junit.Test;
import static org.junit.Assert.*;

public class StringEscapeUtilsLLMTest {

    @Test(expected = IllegalArgumentException.class)
    public void testEscapeJavaStyleStringWithNullWriter() throws IOException {
        StringWriter writer = null;
        String str = "test";
        boolean escapeSingleQuote = false;
        StringEscapeUtils.escapeJavaStyleString(writer, str, escapeSingleQuote);
    }

    @Test
    public void testEscapeJavaStyleStringWithEmptyString() throws IOException {
        StringWriter writer = new StringWriter();
        String str = "";
        boolean escapeSingleQuote = false;
        StringEscapeUtils.escapeJavaStyleString(writer, str, escapeSingleQuote);
        assertEquals("", writer.toString());
    }

    @Test
    public void testEscapeJavaStyleStringWithSimpleString() throws IOException {
        StringWriter writer = new StringWriter();
        String str = "Hello, World!";
        boolean escapeSingleQuote = false;
        StringEscapeUtils.escapeJavaStyleString(writer, str, escapeSingleQuote);
        assertEquals("Hello, World!", writer.toString());
    }

    @Test
    public void testEscapeJavaStyleStringWithSpecialCharacters() throws IOException {
        StringWriter writer = new StringWriter();
        String str = "\b\n\t\f\r'\"\\";
        boolean escapeSingleQuote = true;
        StringEscapeUtils.escapeJavaStyleString(writer, str, escapeSingleQuote);
        assertEquals("\\b\\n\\t\\f\\r\\'\\\"\\\\", writer.toString());
    }

    @Test
    public void testEscapeJavaStyleStringWithUnicodeCharacter() throws IOException {
        StringWriter writer = new StringWriter();
        String str = "😊";
        boolean escapeSingleQuote = false;
        StringEscapeUtils.escapeJavaStyleString(writer, str, escapeSingleQuote);
        assertEquals("\\u1F60A", writer.toString());
    }
}
