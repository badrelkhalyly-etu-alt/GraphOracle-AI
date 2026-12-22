package org.apache.commons.csv;

import org.junit.Test;
import org.junit.Assert;
import java.util.Map;
import java.util.LinkedHashMap;

public class CSVParserLLMTest {

    @Test
    public void testGetHeaderMap() {
        // Create a CSVParser object
        CSVParser csvParser = new CSVParser(null, CSVFormat.DEFAULT);

        // Create a LinkedHashMap to simulate the headerMap
        Map<String, Integer> headerMap = new LinkedHashMap<>();
        headerMap.put("column1", 0);
        headerMap.put("column2", 1);
        headerMap.put("column3", 2);

        // Set the headerMap of the CSVParser object
        csvParser.headerMap = headerMap;

        // Get the headerMap from the CSVParser object
        Map<String, Integer> result = csvParser.getHeaderMap();

        // Assert that the result is not null
        Assert.assertNotNull(result);

        // Assert that the result is a LinkedHashMap
        Assert.assertTrue(result instanceof LinkedHashMap);

        // Assert that the result has the same size as the headerMap
        Assert.assertEquals(headerMap.size(), result.size());

        // Assert that the result contains the same entries as the headerMap
        Assert.assertEquals(headerMap, result);
    }
}
