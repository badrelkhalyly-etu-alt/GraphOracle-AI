package org.apache.commons.lang;

import java.io.StringWriter;
import java.io.IOException;
import org.junit.Test;
import static org.junit.Assert.*;

public class EntitiesLLMTest {

    private final Entities entities = new Entities();

    @Test
    public void testEscapeWithNullString() {
        StringWriter writer = new StringWriter();
        try {
            entities.escape(writer, null);
            fail("Expected NullPointerException");
        } catch (NullPointerException e) {
            // Expected
        }
    }

    @Test
    public void testEscapeWithEmptyString() throws IOException {
        StringWriter writer = new StringWriter();
        entities.escape(writer, "");
        assertEquals("", writer.toString());
    }

    @Test
    public void testEscapeWithSimpleText() throws IOException {
        StringWriter writer = new StringWriter();
        entities.escape(writer, "Hello World!");
        assertEquals("Hello World!", writer.toString());
    }

    @Test
    public void testEscapeWithSpecialCharacters() throws IOException {
        StringWriter writer = new StringWriter();
        entities.escape(writer, "<>&\"'");
        assertEquals("&lt;&gt;&amp;&quot;&#39;", writer.toString());
    }

    @Test
    public void testEscapeWithNonAsciiCharacters() throws IOException {
        StringWriter writer = new StringWriter();
        entities.escape(writer, "Café Éléphant");
        assertEquals("Café Éléphant", writer.toString());
    }

    @Test
    public void testEscapeWithUnicodeCharacter() throws IOException {
        StringWriter writer = new StringWriter();
        entities.escape(writer, "\u2603"); // Snowman character
        assertEquals "&#9731;", writer.toString());
    }
}
