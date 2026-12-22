package org.apache.commons.csv;

import static org.junit.Assert.*;
import java.io.IOException;
import java.io.StringWriter;
import org.junit.Test;

public class CSVFormatLLMTest {

    @Test
    public void testPrintAndQuoteAll() throws IOException {
        StringWriter out = new StringWriter();
        CSVFormat format = CSVFormat.DEFAULT.withQuoteMode(QuoteMode.ALL);
        format.printAndQuote(null, "test", 0, 4, out, false);
        assertEquals("\"\"", out.toString());
    }

    @Test
    public void testPrintAndQuoteNonNumeric() throws IOException {
        StringWriter out = new StringWriter();
        CSVFormat format = CSVFormat.DEFAULT.withQuoteMode(QuoteMode.NON_NUMERIC);
        format.printAndQuote(123, "123", 0, 3, out, false);
        assertEquals("123", out.toString());
    }

    @Test
    public void testPrintAndQuoteNone() throws IOException {
        StringWriter out = new StringWriter();
        CSVFormat format = CSVFormat.DEFAULT.withQuoteMode(QuoteMode.NONE);
        format.printAndQuote(null, "test", 0, 4, out, false);
        assertEquals("test", out.toString());
    }

    @Test
    public void testPrintAndQuoteMinimalEmptyToken() throws IOException {
        StringWriter out = new StringWriter();
        CSVFormat format = CSVFormat.DEFAULT.withQuoteMode(QuoteMode.MINIMAL);
        format.printAndQuote(null, "", 0, 0, out, true);
        assertEquals("\"\"", out.toString());
    }

    @Test
    public void testPrintAndQuoteMinimalLeadingSpecialChar() throws IOException {
        StringWriter out = new StringWriter();
        CSVFormat format = CSVFormat.DEFAULT.withQuoteMode(QuoteMode.MINIMAL);
        format.printAndQuote(null, "@test", 0, 5, out, false);
        assertEquals("\"@test\"", out.toString());
    }

    @Test
    public void testPrintAndQuoteMinimalTrailingSpace() throws IOException {
        StringWriter out = new StringWriter();
        CSVFormat format = CSVFormat.DEFAULT.withQuoteMode(QuoteMode.MINIMAL);
        format.printAndQuote(null, "test ", 0, 5, out, false);
        assertEquals("\"test \"", out.toString());
    }

    @Test
    public void testPrintAndQuoteMinimalEncapsulatingQuotes() throws IOException {
        StringWriter out = new StringWriter();
        CSVFormat format = CSVFormat.DEFAULT.withQuoteMode(QuoteMode.MINIMAL);
        format.printAndQuote(null, "te\"st", 0, 6, out, false);
        assertEquals("\"te\"\"st\"", out.toString());
    }
}
