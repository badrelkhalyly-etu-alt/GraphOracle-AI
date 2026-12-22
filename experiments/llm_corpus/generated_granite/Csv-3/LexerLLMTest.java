package org.apache.commons.csv;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertTrue;
import static org.junit.Assert.fail;

import java.io.IOException;
import java.io.StringReader;

import org.apache.commons.csv.Lexer;
import org.junit.Test;

public class LexerLLMTest {

    @Test
    public void testReadEscape() throws IOException {
        final Lexer lexer = new Lexer(new ExtendedBufferedReader(new StringReader("\\r\\n\\t\\b\\f\"'\\u0000\\u001F")));
        assertEquals(Lexer.CR, lexer.readEscape());
        assertEquals(Lexer.LF, lexer.readEscape());
        assertEquals(Lexer.TAB, lexer.readEscape());
        assertEquals(Lexer.BACKSPACE, lexer.readEscape());
        assertEquals(Lexer.FF, lexer.readEscape());
        assertEquals('\"', lexer.readEscape());
        assertEquals('\'', lexer.readEscape());
        assertEquals(0, lexer.readEscape());
        assertEquals(31, lexer.readEscape());
        assertTrue(lexer.isEof());
    }

    @Test
    public void testReadEscapeInvalid() throws IOException {
        final Lexer lexer = new Lexer(new ExtendedBufferedReader(new StringReader("\\x")));
        try {
            lexer.readEscape();
            fail("Expected IOException");
        } catch (final IOException e) {
            // expected
        }
    }

    @Test
    public void testReadEscapeEof() throws IOException {
        final Lexer lexer = new Lexer(new ExtendedBufferedReader(new StringReader("\\\\")));
        try {
            lexer.readEscape();
            fail("Expected IOException");
        } catch (final IOException e) {
            // expected
        }
    }
}
