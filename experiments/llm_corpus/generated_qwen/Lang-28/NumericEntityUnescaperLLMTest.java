package org.apache.commons.lang3.text.translate;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertTrue;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertNull;
import static org.junit.Assert.assertNotNull;

import java.io.StringWriter;
import java.io.IOException;

import org.junit.Test;

public class NumericEntityUnescaperLLMTest {

    private NumericEntityUnescaper unescaper = new NumericEntityUnescaper();

    @Test
    public void testTranslateDecimal() throws IOException {
        StringWriter writer = new StringWriter();
        assertEquals(5, unescaper.translate("&#97;", 0, writer));
        assertEquals("a", writer.toString());
    }

    @Test
    public void testTranslateHex() throws IOException {
        StringWriter writer = new StringWriter();
        assertEquals(6, unescaper.translate("&#x61;", 0, writer));
        assertEquals("a", writer.toString());
    }

    @Test
    public void testTranslateInvalidDecimal() throws IOException {
        StringWriter writer = new StringWriter();
        assertEquals(0, unescaper.translate("&#abc;", 0, writer));
        assertTrue(writer.toString().isEmpty());
    }

    @Test
    public void testTranslateInvalidHex() throws IOException {
        StringWriter writer = new StringWriter();
        assertEquals(0, unescaper.translate("&#xabc;", 0, writer));
        assertTrue(writer.toString().isEmpty());
    }

    @Test
    public void testTranslateNoPrefix() throws IOException {
        StringWriter writer = new StringWriter();
        assertEquals(0, unescaper.translate("&#", 0, writer));
        assertTrue(writer.toString().isEmpty());
    }

    @Test
    public void testTranslateMissingSemicolon() throws IOException {
        StringWriter writer = new StringWriter();
        assertEquals(0, unescaper.translate("&#", 0, writer));
        assertTrue(writer.toString().isEmpty());
    }

    @Test
    public void testTranslateEmptyInput() throws IOException {
        StringWriter writer = new StringWriter();
        assertEquals(0, unescaper.translate("", 0, writer));
        assertTrue(writer.toString().isEmpty());
    }

    @Test
    public void testTranslateNonNumericEntity() throws IOException {
        StringWriter writer = new StringWriter();
        assertEquals(0, unescaper.translate("&nonnumeric;", 0, writer));
        assertTrue(writer.toString().isEmpty());
    }
}
