package org.apache.commons.csv;

import org.junit.Test;
import org.junit.Assert;
import java.util.Map;
import java.util.HashMap;

public class CSVRecordLLMTest {

    @Test
    public void testGet_withValidName() {
        // Create a mock CSVRecord
        CSVRecord record = new CSVRecord(null) {
            private Map<String, Integer> mapping = new HashMap<>();
            private String[] values = new String[]{"value1", "value2", "value3"};

            {
                mapping.put("name1", 0);
                mapping.put("name2", 1);
                mapping.put("name3", 2);
            }

            @Override
            public String get(final String name) {
                if (mapping == null) {
                    throw new IllegalStateException(
                            "No header mapping was specified, the record values can't be accessed by name");
                }
                final Integer index = mapping.get(name);
                return index != null ? values[index.intValue()] : null;
            }
        };

        // Test get method with valid name
        Assert.assertEquals("value1", record.get("name1"));
        Assert.assertEquals("value2", record.get("name2"));
        Assert.assertEquals("value3", record.get("name3"));
    }

    @Test(expected = IllegalStateException.class)
    public void testGet_withNoHeaderMapping() {
        // Create a mock CSVRecord with no header mapping
        CSVRecord record = new CSVRecord(null) {
            private String[] values = new String[]{"value1", "value2", "value3"};

            @Override
            public String get(final String name) {
                return null;
            }
        };

        // Test get method with no header mapping
        record.get("name1");
    }
}
