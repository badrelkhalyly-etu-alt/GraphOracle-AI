package org.apache.commons.csv;

import org.apache.commons.csv.CSVFormat;
import org.apache.commons.csv.QuoteMode;
import org.junit.Test;

import java.io.IOException;
import java.io.StringWriter;

import static org.junit.Assert.assertEquals;

public class CSVFormatLLMTest {

    @Test
    public void testPrintAndQuote() throws IOException {
        CSVFormat csvFormat = CSVFormat.DEFAULT;
        StringWriter writer = new StringWriter();

        // Test with MINIMAL quote mode
        csvFormat.setQuoteMode(QuoteMode.MINIMAL);
        csvFormat.printAndQuote(csvFormat, "test", 0, 4, writer, true);
        assertEquals("\"test\"", writer.toString());

        writer.getBuffer().setLength(0); // clear the writer

        // Test with NONE quote mode
        csvFormat.setQuoteMode(QuoteMode.NONE);
        csvFormat.printAndQuote(csvFormat, "test", 0, 4, writer, true);
        assertEquals("test", writer.toString());

        writer.getBuffer().setLength(0); // clear the writer

        // Test with ALL quote mode
        csvFormat.setQuoteMode(QuoteMode.ALL);
        csvFormat.printAndQuote(csvFormat, "test", 0, 4, writer, true);
        assertEquals("\"test\"", writer.toString());

        writer.getBuffer().setLength(0); // clear the writer

        // Test with NON_NUMERIC quote mode
        csvFormat.setQuoteMode(QuoteMode.NON_NUMERIC);
        csvFormat.printAndQuote(csvFormat, "test", 0, 4, writer, true);
        assertEquals("\"test\"", writer.toString());

        writer.getBuffer().setLength(0); // clear the writer

        // Test with unexpected quote mode
        try {
            csvFormat.setQuoteMode(null);
            csvFormat.printAndQuote(csvFormat, "test", 0, 4, writer, true);
        } catch (IllegalStateException e) {
            assertEquals("Unexpected Quote value: null", e.getMessage());
        }
    }
}
