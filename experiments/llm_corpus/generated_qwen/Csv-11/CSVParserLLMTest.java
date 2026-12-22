package org.apache.commons.csv;

import static org.junit.Assert.*;
import java.io.StringReader;
import java.util.Arrays;
import java.util.Map;
import org.junit.Before;
import org.junit.Test;

public class CSVParserLLMTest {

    private CSVFormat csvFormat;
    private CSVParser parser;

    @Before
    public void setUp() {
        csvFormat = CSVFormat.DEFAULT.withFirstRecordAsHeader();
    }

    @Test
    public void testInitializeHeaderWithDefaultFormat() throws Exception {
        String input = "name,age\nAlice,30\nBob,25";
        parser = new CSVParser(new StringReader(input), csvFormat);

        Map<String, Integer> headerMap = parser.initializeHeader();

        assertNotNull(headerMap);
        assertEquals(2, headerMap.size());
        assertTrue(headerMap.containsKey("name"));
        assertTrue(headerMap.containsKey("age"));
        assertEquals(Integer.valueOf(0), headerMap.get("name"));
        assertEquals(Integer.valueOf(1), headerMap.get("age"));
    }

    @Test
    public void testInitializeHeaderWithNoHeader() throws Exception {
        String input = "Alice,30\nBob,25";
        parser = new CSVParser(new StringReader(input), csvFormat.withHeader());

        Map<String, Integer> headerMap = parser.initializeHeader();

        assertNull(headerMap);
    }

    @Test(expected = IllegalArgumentException.class)
    public void testInitializeHeaderWithDuplicateHeader() throws Exception {
        String input = "name,name\nAlice,30\nBob,25";
        parser = new CSVParser(new StringReader(input), csvFormat);

        parser.initializeHeader();
    }

    @Test
    public void testInitializeHeaderWithEmptyHeaderAndIgnoreEmptyHeadersFalse() throws Exception {
        String input = "\nname,age\nAlice,30\nBob,25";
        parser = new CSVParser(new StringReader(input), csvFormat.withIgnoreEmptyHeaders(false));

        Map<String, Integer> headerMap = parser.initializeHeader();

        assertNotNull(headerMap);
        assertEquals(2, headerMap.size());
        assertTrue(headerMap.containsKey(""));
        assertTrue(headerMap.containsKey("age"));
        assertEquals(Integer.valueOf(0), headerMap.get(""));
        assertEquals(Integer.valueOf(1), headerMap.get("age"));
    }

    @Test
    public void testInitializeHeaderWithEmptyHeaderAndIgnoreEmptyHeadersTrue() throws Exception {
        String input = "\nname,age\nAlice,30\nBob,25";
        parser = new CSVParser(new StringReader(input), csvFormat.withIgnoreEmptyHeaders(true));

        Map<String, Integer> headerMap = parser.initializeHeader();

        assertNotNull(headerMap);
        assertEquals(1, headerMap.size());
        assertTrue(headerMap.containsKey("age"));
        assertEquals(Integer.valueOf(1), headerMap.get("age"));
    }

    @Test
    public void testInitializeHeaderWithSkipHeaderRecordTrue() throws Exception {
        String input = "name,age\nAlice,30\nBob,25";
        parser = new CSVParser(new StringReader(input), csvFormat.withSkipHeaderRecord(true));

        Map<String, Integer> headerMap = parser.initializeHeader();

        assertNotNull(headerMap);
        assertEquals(2, headerMap.size());
        assertTrue(headerMap.containsKey("name"));
        assertTrue(headerMap.containsKey("age"));
        assertEquals(Integer.valueOf(0), headerMap.get("name"));
        assertEquals(Integer.valueOf(1), headerMap.get("age"));
    }

    @Test
    public void testInitializeHeaderWithSkipHeaderRecordFalse() throws Exception {
        String input = "name,age\nAlice,30\nBob,25";
        parser = new CSVParser(new StringReader(input), csvFormat.withSkipHeaderRecord(false));

        Map<String, Integer> headerMap = parser.initializeHeader();

        assertNotNull(headerMap);
        assertEquals(2, headerMap.size());
        assertTrue(headerMap.containsKey("name"));
        assertTrue(headerMap.containsKey("age"));
        assertEquals(Integer.valueOf(0), headerMap.get("name"));
        assertEquals(Integer.valueOf(1), headerMap.get("age"));
    }
}
