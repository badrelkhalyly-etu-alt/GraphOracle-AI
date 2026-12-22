package org.apache.commons.lang;

import org.junit.Test;
import org.junit.Assert;

import java.io.IOException;
import java.io.StringWriter;

public class StringEscapeUtilsLLMTest {

    @Test
    public void testEscapeJavaStyleString_nullWriter() {
        try {
            StringEscapeUtils.escapeJavaStyleString(null, "test", true);
            Assert.fail("Expected IllegalArgumentException");
        } catch (IllegalArgumentException e) {
            Assert.assertEquals("The Writer must not be null", e.getMessage());
        }
    }

    @Test
    public void testEscapeJavaStyleString_nullString() throws IOException {
        StringWriter writer = new StringWriter();
        StringEscapeUtils.escapeJavaStyleString(writer, null, true);
        Assert.assertEquals("", writer.toString());
    }

    @Test
    public void testEscapeJavaStyleString_escapeSingleQuote() throws IOException {
        StringWriter writer = new StringWriter();
        StringEscapeUtils.escapeJavaStyleString(writer, "test'string", true);
        Assert.assertEquals("test\\'string", writer.toString());
    }

    @Test
    public void testEscapeJavaStyleString_noEscapeSingleQuote() throws IOException {
        StringWriter writer = new StringWriter();
        StringEscapeUtils.escapeJavaStyleString(writer, "test'string", false);
        Assert.assertEquals("test'string", writer.toString());
    }

    @Test
    public void testEscapeJavaStyleString_specialCharacters() throws IOException {
        StringWriter writer = new StringWriter();
        StringEscapeUtils.escapeJavaStyleString(writer, "\b\n\t\f\r", true);
        Assert.assertEquals("\\b\\n\\t\\f\\r", writer.toString());
    }

    @Test
    public void testEscapeJavaStyleString_unicodeCharacters() throws IOException {
        StringWriter writer = new StringWriter();
        StringEscapeUtils.escapeJavaStyleString(writer, "𝓗𝓮𝓵𝓵𝓸", true);
        Assert.assertEquals("\\uD834\\uDF27\\uD834\\uDF65\\uD834\\uDF65\\uD834\\uDF78", writer.toString());
    }
}
