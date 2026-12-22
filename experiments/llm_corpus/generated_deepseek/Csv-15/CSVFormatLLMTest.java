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
        CSVFormat csvFormat = CSVFormat.DEFAULT.withQuoteMode(QuoteMode.MINIMAL);
        StringWriter writer = new StringWriter();
        csvFormat.printAndQuote(null, "test", 0, 4, writer, true);
        assertEquals("\"test\"", writer.toString());

        writer.getBuffer().setLength(0);
        csvFormat.printAndQuote(null, "test", 0, 4, writer, false);
        assertEquals("test", writer.toString());

        writer.getBuffer().setLength(0);
        csvFormat.printAndQuote(null, "", 0, 0, writer, true);
        assertEquals("\"\"", writer.toString());

        writer.getBuffer().setLength(0);
        csvFormat.printAndQuote(null, "123", 0, 3, writer, true);
        assertEquals("123", writer.toString());

        writer.getBuffer().setLength(0);
        csvFormat.printAndQuote(null, "123", 0, 3, writer, false);
        assertEquals("123", writer.toString());

        writer.getBuffer().setLength(0);
        csvFormat.printAndQuote(null, "1,2,3", 0, 5, writer, true);
        assertEquals("\"1,2,3\"", writer.toString());

        writer.getBuffer().setLength(0);
        csvFormat.printAndQuote(null, "1,2,3", 0, 5, writer, false);
        assertEquals("1,2,3", writer.toString());
    }
}
