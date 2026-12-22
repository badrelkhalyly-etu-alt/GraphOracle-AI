package org.apache.commons.csv;

import static org.junit.Assert.*;
import java.io.StringReader;
import java.util.LinkedHashMap;
import java.util.Map;
import org.junit.Before;
import org.junit.Test;

public class CSVParserLLMTest {

    private CSVParser parser;

    @Before
    public void setUp() throws Exception {
        String csvData = "name,age,city\nAlice,30,New York\nBob,25,Los Angeles";
        parser = new CSVParser(new StringReader(csvData), CSVFormat.DEFAULT.withFirstRecordAsHeader());
    }

    @Test
    public void testGetHeaderMap() {
        Map<String, Integer> headerMap = parser.getHeaderMap();
        
        assertNotNull("Header map should not be null", headerMap);
        assertEquals("Header map size should be 3", 3, headerMap.size());
        
        assertTrue("Header map should contain 'name' at index 0", headerMap.containsKey("name") && headerMap.get("name") == 0);
        assertTrue("Header map should contain 'age' at index 1", headerMap.containsKey("age") && headerMap.get("age") == 1);
        assertTrue("Header map should contain 'city' at index 2", headerMap.containsKey("city") && headerMap.get("city") == 2);
        
        // Check if the map is an instance of LinkedHashMap to ensure it maintains insertion order
        assertTrue("Header map should be an instance of LinkedHashMap", headerMap instanceof LinkedHashMap);
    }
}
