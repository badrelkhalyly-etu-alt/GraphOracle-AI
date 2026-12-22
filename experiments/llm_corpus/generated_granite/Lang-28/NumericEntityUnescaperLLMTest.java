package org.apache.commons.lang3.text.translate;

import static org.junit.Assert.assertEquals;

import java.io.IOException;
import java.io.StringWriter;
import java.io.Writer;

import org.junit.Test;

public class NumericEntityUnescaperLLMTest {

    @Test
    public void test_translate_hex() throws IOException {
        NumericEntityUnescaper u = NumericEntityUnescaper.between('0', '9');
        Writer out = new StringWriter();
        assertEquals(2, u.translate("&amp;", 0, out));
        assertEquals("&", out.toString());
    }

    @Test
    public void test_translate_dec() throws IOException {
        NumericEntityUnescaper u = NumericEntityUnescaper.between('0', '9');
        Writer out = new StringWriter();
        assertEquals(2, u.translate("&#38;", 0, out));
        assertEquals("&", out.toString());
    }

    @Test
    public void test_translate_hex_upper() throws IOException {
        NumericEntityUnescaper u = NumericEntityUnescaper.between('0', '9');
        Writer out = new StringWriter();
        assertEquals(2, u.translate("&#x26;", 0, out));
        assertEquals("&", out.toString());
    }

    @Test
    public void test_translate_hex_invalid() throws IOException {
        NumericEntityUnescaper u = NumericEntityUnescaper.between('0', '9');
        Writer out = new StringWriter();
        assertEquals(0, u.translate("&#x2g;", 0, out));
        assertEquals("", out.toString());
    }

    @Test
    public void test_translate_dec_invalid() throws IOException {
        NumericEntityUnescaper u = NumericEntityUnescaper.between('0', '9');
        Writer out = new StringWriter();
        assertEquals(0, u.translate("&#256;", 0, out));
        assertEquals("", out.toString());
    }

    @Test
    public void test_translate_no_escape() throws IOException {
        NumericEntityUnescaper u = NumericEntityUnescaper.between('0', '9');
        Writer out = new StringWriter();
        assertEquals(0, u.translate("&#26;", 0, out));
        assertEquals("", out.toString());
    }
}
