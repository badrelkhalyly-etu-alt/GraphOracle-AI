package org.apache.commons.csv;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.io.IOException;

import org.junit.jupiter.api.Test;

class CSVFormatLLMTest {

    @Test
    void testPrintAndQuote_nullObject() throws IOException {
        final Appendable out = new StringBuilder();
        final CharSequence value = "value";
        final int offset = 0;
        final int len = 5;
        final boolean newRecord = true;
        CSVFormat.DEFAULT.printAndQuote(null, value, offset, len, out, newRecord);
        assertEquals("value", out.toString());
    }

    @Test
    void testPrintAndQuote_nullValue() throws IOException {
        final Appendable out = new StringBuilder();
        final Object object = new Object();
        final int offset = 0;
        final int len = 5;
        final boolean newRecord = true;
        CSVFormat.DEFAULT.printAndQuote(object, null, offset, len, out, newRecord);
        assertEquals("", out.toString());
    }

    @Test
    void testPrintAndQuote_emptyValue() throws IOException {
        final Appendable out = new StringBuilder();
        final Object object = new Object();
        final CharSequence value = "";
        final int offset = 0;
        final int len = 0;
        final boolean newRecord = true;
        CSVFormat.DEFAULT.printAndQuote(object, value, offset, len, out, newRecord);
        assertEquals("", out.toString());
    }

    @Test
    void testPrintAndQuote_minimalMode() throws IOException {
        final Appendable out = new StringBuilder();
        final Object object = new Object();
        final CharSequence value = "value";
        final int offset = 0;
        final int len = 5;
        final boolean newRecord = true;
        CSVFormat.DEFAULT.printAndQuote(object, value, offset, len, out, newRecord);
        assertEquals("value", out.toString());
    }

    @Test
    void testPrintAndQuote_minimalMode_withNewline() throws IOException {
        final Appendable out = new StringBuilder();
        final Object object = new Object();
        final CharSequence value = "value\n";
        final int offset = 0;
        final int len = 6;
        final boolean newRecord = true;
        CSVFormat.DEFAULT.printAndQuote(object, value, offset, len, out, newRecord);
        assertEquals("\"value\n\"", out.toString());
    }

    @Test
    void testPrintAndQuote_minimalMode_withCarriageReturn() throws IOException {
        final Appendable out = new StringBuilder();
        final Object object = new Object();
        final CharSequence value = "value\r";
        final int offset = 0;
        final int len = 6;
        final boolean newRecord = true;
        CSVFormat.DEFAULT.printAndQuote(object, value, offset, len, out, newRecord);
        assertEquals("\"value\r\"", out.toString());
    }

    @Test
    void testPrintAndQuote_minimalMode_withCarriageReturnAndNewline() throws IOException {
        final Appendable out = new StringBuilder();
        final Object object = new Object();
        final CharSequence value = "value\r\n";
        final int offset = 0;
        final int len = 7;
        final boolean newRecord = true;
        CSVFormat.DEFAULT.printAndQuote(object, value, offset, len, out, newRecord);
        assertEquals("\"value\r\n\"", out.toString());
    }

    @Test
    void testPrintAndQuote_minimalMode_withDoubleQuote() throws IOException {
        final Appendable out = new StringBuilder();
        final Object object = new Object();
        final CharSequence value = "value\"";
        final int offset = 0;
        final int len = 7;
        final boolean newRecord = true;
        CSVFormat.DEFAULT.printAndQuote(object, value, offset, len, out, newRecord);
        assertEquals("\"value\"\"", out.toString());
    }

    @Test
    void testPrintAndQuote_minimalMode_withCarriageReturnAndDoubleQuote() throws IOException {
        final Appendable out = new StringBuilder();
        final Object object = new Object();
        final CharSequence value = "value\"";
        final int offset = 0;
        final int len = 7;
        final boolean newRecord = true;
        CSVFormat.DEFAULT.printAndQuote(object, value, offset, len, out, newRecord);
        assertEquals("\"value\"\"", out.toString());
    }

    @Test
    void testPrintAndQuote_minimalMode_withNewlineAndDoubleQuote() throws IOException {
        final Appendable out = new StringBuilder();
        final Object object = new Object();
        final CharSequence value = "value\"";
        final int offset = 0;
        final int len = 7;
        final boolean newRecord = true;
        CSVFormat.DEFAULT.printAndQuote(object, value, offset, len, out, newRecord);
        assertEquals("\"value\"\"", out.toString());
    }

    @Test
    void testPrintAndQuote_minimalMode_withCarriageReturnNewlineAndDoubleQuote() throws IOException {
        final Appendable out = new StringBuilder();
        final Object object = new Object();
        final CharSequence value = "value\"";
        final int offset = 0;
        final int len = 7;
        final boolean newRecord = true;
        CSVFormat.DEFAULT.printAndQuote(object, value, offset, len, out, newRecord);
        assertEquals("\"value\"\"", out.toString());
    }

    @Test
    void testPrintAndQuote_minimalMode_withCarriageReturnNewlineAndDoubleQuoteAndSpace() throws IOException {
        final Appendable out = new StringBuilder();
        final Object object = new Object();
        final CharSequence value = "value \"";
        final int offset = 0;
        final int len = 8;
        final boolean newRecord = true;
        CSVFormat.DEFAULT.printAndQuote(object, value, offset, len, out, newRecord);
        assertEquals("\"value \"\"", out.toString());
    }

    @Test
    void testPrintAndQuote_minimalMode_withCarriageReturnNewlineAndDoubleQuoteAndTab() throws IOException {
        final Appendable out = new StringBuilder();
        final Object object = new Object();
        final CharSequence value = "value \"";
        final int offset = 0;
        final int len = 8;
        final boolean newRecord = true;
        CSVFormat.DEFAULT.printAndQuote(object, value, offset, len, out, newRecord);
        assertEquals("\"value \"\"", out.toString());
    }

    @Test
    void testPrintAndQuote_minimalMode_withCarriageReturnNewlineAndDoubleQuoteAndTabAndSpace() throws IOException {
        final Appendable out = new StringBuilder();
        final Object object = new Object();
        final CharSequence value = "value \" ";
        final int offset = 0;
        final int len = 9;
        final boolean newRecord = true;
        CSV