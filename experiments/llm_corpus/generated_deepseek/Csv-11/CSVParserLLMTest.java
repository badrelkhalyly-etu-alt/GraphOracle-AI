package org.apache.commons.csv;

import org.apache.commons.csv.CSVFormat;
import org.apache.commons.csv.CSVParser;
import org.apache.commons.csv.CSVRecord;
import org.junit.Test;

import java.io.IOException;
import java.io.StringReader;
import java.util.Map;

import static org.junit.Assert.*;

public class CSVParserLLMTest {

    @Test
    public void testInitializeHeader_NoHeader() throws IOException {
        CSVFormat format = CSVFormat.DEFAULT.withHeader();
        CSVParser parser = new CSVParser(new StringReader("line1,line1\nline2,line2"), format);
        Map<String, Integer> headerMap = parser.initializeHeader();
        assertNull("Header map should be null when there is no header", headerMap);
    }

    @Test
    public void testInitializeHeader_WithHeader() throws IOException {
        CSVFormat format = CSVFormat.DEFAULT.withHeader("Header1", "Header2");
        CSVParser parser = new CSVParser(new StringReader("Header1,Header2\nline1,line1\nline2,line2"), format);
        Map<String, Integer> headerMap = parser.initializeHeader();
        assertNotNull("Header map should not be null when there is a header", headerMap);
        assertEquals("Header map size should be 2", 2, headerMap.size());
        assertEquals("Index of 'Header1' should be 0", 0, headerMap.get("Header1").intValue());
        assertEquals("Index of 'Header2' should be 1", 1, headerMap.get("Header2").intValue());
    }

    @Test(expected = IllegalArgumentException.class)
    public void testInitializeHeader_DuplicateHeader() throws IOException {
        CSVFormat format = CSVFormat.DEFAULT.withHeader("Header1", "Header1");
        CSVParser parser = new CSVParser(new StringReader("Header1,Header1\nline1,line1\nline2,line2"), format);
        parser.initializeHeader();
    }

    @Test
    public void testInitializeHeader_EmptyHeader() throws IOException {
        CSVFormat format = CSVFormat.DEFAULT.withHeader("Header1", "");
        CSVParser parser = new CSVParser(new StringReader("Header1\nline1\nline2"), format);
        Map<String, Integer> headerMap = parser.initializeHeader();
        assertNotNull("Header map should not be null when there is an empty header", headerMap);
        assertEquals("Header map size should be 2", 2, headerMap.size());
        assertEquals("Index of 'Header1' should be 0", 0, headerMap.get("Header1").intValue());
        assertEquals("Index of '' should be 1", 1, headerMap.get("").intValue());
    }
}
