package org.apache.commons.csv;

import org.apache.commons.csv.CSVFormat;
import org.apache.commons.csv.Quote;
import org.junit.Test;
import static org.junit.Assert.*;

public class CSVFormatLLMTest {

    @Test
    public void testCSVFormat() {
        char delimiter = ',';
        Character quoteChar = '"';
        Quote quotePolicy = Quote.MINIMAL;
        Character commentStart = '#';
        Character escape = '\\';
        boolean ignoreSurroundingSpaces = true;
        boolean ignoreEmptyLines = false;
        String recordSeparator = "\n";
        String nullString = "";
        String[] header = {"Column1", "Column2", "Column3"};
        boolean skipHeaderRecord = false;

        CSVFormat csvFormat = CSVFormat.DEFAULT.withDelimiter(delimiter)
                .withQuoteChar(quoteChar)
                .withQuotePolicy(quotePolicy)
                .withCommentChar(commentStart)
                .withEscapeChar(escape)
                .withIgnoreSurroundingSpaces(ignoreSurroundingSpaces)
                .withIgnoreEmptyLines(ignoreEmptyLines)
                .withRecordSeparator(recordSeparator)
                .withNullString(nullString)
                .withHeader(header)
                .withSkipHeaderRecord(skipHeaderRecord);

        assertEquals(delimiter, csvFormat.getDelimiter());
        assertEquals(quoteChar, csvFormat.getQuoteChar());
        assertEquals(quotePolicy, csvFormat.getQuote());
        assertEquals(commentStart, csvFormat.getCommentChar());
        assertEquals(escape, csvFormat.getEscape());
        assertTrue(csvFormat.getIgnoreSurroundingSpaces());
        assertFalse(csvFormat.getIgnoreEmptyLines());
        assertEquals(recordSeparator, csvFormat.getRecordSeparator());
        assertEquals(nullString, csvFormat.getNullString());
        assertArrayEquals(header, csvFormat.getHeader());
        assertFalse(csvFormat.getSkipHeaderRecord());
    }
}
