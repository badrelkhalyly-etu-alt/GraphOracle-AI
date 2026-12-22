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
        assertEquals('a', writer.toString().charAt(0));
    }

    @Test
    public void testTranslateHex() throws IOException {
        StringWriter writer = new StringWriter();
        assertEquals(6, unescaper.translate("&#x61;", 0, writer));
        assertEquals('a', writer.toString().charAt(0));
    }

    @Test
    public void testTranslateNoSemicolon() throws IOException {
        StringWriter writer = new StringWriter();
        assertEquals(4, unescaper.translate("&#97", 0, writer));
        assertEquals('a', writer.toString().charAt(0));
    }

    @Test
    public void testTranslateInvalidNumber() throws IOException {
        StringWriter writer = new StringWriter();
        assertEquals(0, unescaper.translate("&#abc;", 0, writer));
        assertTrue(writer.toString().isEmpty());
    }

    @Test
    public void testTranslateLargeNumber() throws IOException {
        StringWriter writer = new StringWriter();
        assertEquals(8, unescaper.translate("&#1114111;", 0, writer)); // U+10FFFF
        assertEquals('\uDBFF\uDCFF', writer.toString().charAt(0));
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
        assertEquals(0, unescaper.translate("&notnumeric;", 0, writer));
        assertTrue(writer.toString().isEmpty());
    }

    @Test
    public void testTranslatePartialNumericEntity() throws IOException {
        StringWriter writer = new StringWriter();
        assertEquals(0, unescaper.translate("&#", 0, writer));
        assertTrue(writer.toString().isEmpty());
    }

    @Test
    public void testTranslateTrailingGarbage() throws IOException {
        StringWriter writer = new StringWriter();
        assertEquals(0, unescaper.translate("&#97;garbage", 0, writer));
        assertEquals('a', writer.toString().charAt(0));
    }
}
