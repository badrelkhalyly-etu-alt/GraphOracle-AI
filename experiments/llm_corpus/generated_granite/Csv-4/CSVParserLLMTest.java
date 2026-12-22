package org.apache.commons.csv;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertNotNull;
import static org.junit.Assert.assertTrue;

import java.io.IOException;
import java.io.Reader;
import java.io.StringReader;
import java.util.LinkedHashMap;
import java.util.Map;

import org.apache.commons.csv.CSVFormat;
import org.apache.commons.csv.CSVParser;
import org.junit.Test;

public class CSVParserLLMTest {

    @Test
    public void testHeaderMap() throws IOException {
        final String CSV_DATA = "a,b,c\n1,2,3\n";
        final Reader reader = new StringReader(CSV_DATA);
        final CSVParser parser = CSVFormat.DEFAULT.parse(reader);
        final Map<String, Integer> headerMap = parser.getHeaderMap();
        assertNotNull("Header map should not be null", headerMap);
        assertEquals("Header map should have 3 entries", 3, headerMap.size());
        assertTrue("Header map should contain key 'a'", headerMap.containsKey("a"));
        assertTrue("Header map should contain key 'b'", headerMap.containsKey("b"));
        assertTrue("Header map should contain key 'c'", headerMap.containsKey("c"));
        assertEquals("Header map should contain value 0 for key 'a'", Integer.valueOf(0), headerMap.get("a"));
        assertEquals("Header map should contain value 1 for key 'b'", Integer.valueOf(1), headerMap.get("b"));
        assertEquals("Header map should contain value 2 for key 'c'", Integer.valueOf(2), headerMap.get("c"));
    }
}
