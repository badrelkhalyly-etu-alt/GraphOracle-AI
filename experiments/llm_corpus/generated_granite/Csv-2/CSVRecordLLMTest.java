package org.apache.commons.csv;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.HashMap;
import java.util.Map;

import org.apache.commons.csv.CSVRecord;
import org.junit.jupiter.api.Test;

class CSVRecordLLMTest {

    @Test
    void testNullName() {
        final CSVRecord record = CSVRecord.parse("a,b,c");
        final Map<String, Integer> mapping = new HashMap<>();
        mapping.put("a", 0);
        mapping.put("b", 1);
        mapping.put("c", 2);
        record.setMapping(mapping);
        final String value = record.get(null);
        assertNull(value);
    }

    @Test
    void testNonExistentName() {
        final CSVRecord record = CSVRecord.parse("a,b,c");
        final Map<String, Integer> mapping = new HashMap<>();
        mapping.put("a", 0);
        mapping.put("b", 1);
        mapping.put("c", 2);
        record.setMapping(mapping);
        final String value = record.get("d");
        assertNull(value);
    }

    @Test
    void testNoMapping() {
        final CSVRecord record = CSVRecord.parse("a,b,c");
        final String value = record.get("a");
        assertNull(value);
    }

    @Test
    void testNoMappingButNameFound() {
        final CSVRecord record = CSVRecord.parse("a,b,c");
        final String value = record.get("a");
        assertNull(value);
    }

    @Test
    void testNullMapping() {
        final CSVRecord record = CSVRecord.parse("a,b,c");
        record.setMapping(null);
        final String value = record.get("a");
        assertNull(value);
    }

    @Test
    void test inconsistentRecord() {
        final CSVRecord record = CSVRecord.parse("a,b,c");
        final Map<String, Integer> mapping = new HashMap<>();
        mapping.put("a", 0);
        mapping.put("b", 1);
        mapping.put("c", 2);
        record.setMapping(mapping);
        final IllegalStateException exception =
                assertThrows(IllegalStateException.class, () -> record.isConsistent());
        assertTrue(exception.getMessage().contains("record values can't be accessed by name"));
    }

    @Test
    void testConsistentRecord() {
        final CSVRecord record = CSVRecord.parse("a,b,c");
        final Map<String, Integer> mapping = new HashMap<>();
        mapping.put("a", 0);
        mapping.put("b", 1);
        mapping.put("c", 2);
        record.setMapping(mapping);
        assertTrue(record.isConsistent());
    }
}
