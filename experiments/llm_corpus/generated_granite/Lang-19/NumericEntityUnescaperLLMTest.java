package org.apache.commons.lang3.text.translate;

import static org.junit.Assert.assertEquals;

import java.io.IOException;
import java.io.StringWriter;
import java.io.Writer;

import org.junit.Test;

public class NumericEntityUnescaperLLMTest {

    @Test
    public void test_translate_numeric_entity_hex() throws IOException {
        NumericEntityUnescaper u = new NumericEntityUnescaper();
        Writer out = new StringWriter();
        assertEquals(2, u.translate("&amp;", 0, out));
        assertEquals("&#", out.toString());
    }

    @Test
    public void test_translate_numeric_entity_dec() throws IOException {
        NumericEntityUnescaper u = new NumericEntityUnescaper();
        Writer out = new StringWriter();
        assertEquals(2, u.translate("&#38;", 0, out));
        assertEquals("&", out.toString());
    }

    @Test
    public void test_translate_numeric_entity_hex_2() throws IOException {
        NumericEntityUnescaper u = new NumericEntityUnescaper();
        Writer out = new StringWriter();
        assertEquals(6, u.translate("&#x26;", 0, out));
        assertEquals("&#x26;", out.toString());
    }

    @Test
    public void test_translate_numeric_entity_dec_2() throws IOException {
        NumericEntityUnescaper u = new NumericEntityUnescaper();
        Writer out = new StringWriter();
        assertEquals(6, u.translate("&#12345;", 0, out));
        assertEquals("&#12345;", out.toString());
    }

    @Test
    public void test_translate_numeric_entity_hex_3() throws IOException {
        NumericEntityUnescaper u = new NumericEntityUnescaper();
        Writer out = new StringWriter();
        assertEquals(6, u.translate("&#x10FFFF;", 0, out));
        assertEquals("&#x10FFFF;", out.toString());
    }

    @Test
    public void test_translate_numeric_entity_dec_3() throws IOException {
        NumericEntityUnescaper u = new NumericEntityUnescaper();
        Writer out = new StringWriter();
        assertEquals(6, u.translate("&#1114111;", 0, out));
        assertEquals("&#1114111;", out.toString());
    }

    @Test
    public void test_translate_numeric_entity_hex_4() throws IOException {
        NumericEntityUnescaper u = new NumericEntityUnescaper();
        Writer out = new StringWriter();
        assertEquals(0, u.translate("&#x110000;", 0, out));
        assertEquals("", out.toString());
    }

    @Test
    public void test_translate_numeric_entity_dec_4() throws IOException {
        NumericEntityUnescaper u = new NumericEntityUnescaper();
        Writer out = new StringWriter();
        assertEquals(0, u.translate("&#1114112;", 0, out));
        assertEquals("", out.toString());
    }
}
