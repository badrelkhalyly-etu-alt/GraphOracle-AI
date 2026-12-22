package org.apache.commons.csv;

import static org.junit.Assert.*;
import org.junit.Test;

public class CSVFormatLLMTest {

    @Test(expected = IllegalArgumentException.class)
    public void testDelimiterIsLineBreak() {
        CSVFormat csvFormat = new CSVFormat('\n', ',', Quote.MINIMAL, null, null, false, false, "\n", "", null, false);
    }

    @Test
    public void testValidDelimiter() {
        CSVFormat csvFormat = new CSVFormat(',', ',', Quote.MINIMAL, null, null, false, false, "\n", "", null, false);
        assertEquals(',', csvFormat.getDelimiter());
    }

    @Test
    public void testQuoteChar() {
        CSVFormat csvFormat = new CSVFormat(',', '"', Quote.ALL_NON_NULL, null, null, false, false, "\n", "", null, false);
        assertEquals('"', csvFormat.getQuoteChar().charValue());
    }

    @Test
    public void testQuotePolicy() {
        CSVFormat csvFormat = new CSVFormat(',', '"', Quote.ALL_NON_NULL, null, null, false, false, "\n", "", null, false);
        assertEquals(Quote.ALL_NON_NULL, csvFormat.getQuotePolicy());
    }

    @Test
    public void testCommentStart() {
        CSVFormat csvFormat = new CSVFormat(',', '"', Quote.ALL_NON_NULL, '#', null, false, false, "\n", "", null, false);
        assertEquals('#', csvFormat.getCommentStart().charValue());
    }

    @Test
    public void testEscape() {
        CSVFormat csvFormat = new CSVFormat(',', '"', Quote.ALL_NON_NULL, null, '\\', false, false, "\n", "", null, false);
        assertEquals('\\', csvFormat.getEscape().charValue());
    }

    @Test
    public void testIgnoreSurroundingSpaces() {
        CSVFormat csvFormat = new CSVFormat(',', '"', Quote.ALL_NON_NULL, null, null, true, false, "\n", "", null, false);
        assertTrue(csvFormat.isIgnoreSurroundingSpaces());
    }

    @Test
    public void testIgnoreEmptyLines() {
        CSVFormat csvFormat = new CSVFormat(',', '"', Quote.ALL_NON_NULL, null, null, false, true, "\n", "", null, false);
        assertTrue(csvFormat.isIgnoreEmptyLines());
    }

    @Test
    public void testRecordSeparator() {
        CSVFormat csvFormat = new CSVFormat(',', '"', Quote.ALL_NON_NULL, null, null, false, false, "\r\n", "", null, false);
        assertEquals("\r\n", csvFormat.getRecordSeparator());
    }

    @Test
    public void testNullString() {
        CSVFormat csvFormat = new CSVFormat(',', '"', Quote.ALL_NON_NULL, null, null, false, false, "\n", "NULL", null, false);
        assertEquals("NULL", csvFormat.getNullString());
    }

    @Test
    public void testHeader() {
        String[] header = {"Column1", "Column2"};
        CSVFormat csvFormat = new CSVFormat(',', '"', Quote.ALL_NON_NULL, null, null, false, false, "\n", "", header, false);
        assertArrayEquals(header, csvFormat.getHeader());
    }

    @Test
    public void testSkipHeaderRecord() {
        CSVFormat csvFormat = new CSVFormat(',', '"', Quote.ALL_NON_NULL, null, null, false, false, "\n", "", null, true);
        assertTrue(csvFormat.isSkipHeaderRecord());
    }
}
