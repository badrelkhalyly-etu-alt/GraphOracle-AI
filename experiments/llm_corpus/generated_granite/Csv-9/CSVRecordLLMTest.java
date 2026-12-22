package org.apache.commons.csv;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.HashMap;
import java.util.Map;

import org.apache.commons.csv.CSVRecord;
import org.junit.jupiter.api.Test;

class CSVRecordLLMTest {

    @Test
    void testPutIn() {
        final CSVRecord record = CSVRecord.parse("a,b,c");
        final Map<String, String> map = new HashMap<>();
        final Map<String, String> result = record.putIn(map);
        assertEquals(map, result);
        assertEquals(3, map.size());
        assertEquals("a", map.get("0"));
        assertEquals("b", map.get("1"));
        assertEquals("c", map.get("2"));
    }

    @Test
    void testPutInEmpty() {
        final CSVRecord record = CSVRecord.parse("a,b,c");
        final Map<String, String> map = new HashMap<>();
        final Map<String, String> result = record.putIn(map);
        assertEquals(map, result);
        assertEquals(3, map.size());
        assertEquals("a", map.get("0"));
        assertEquals("b", map.get("1"));
        assertEquals("c", map.get("2"));
    }

    @Test
    void testPutInNull() {
        final CSVRecord record = CSVRecord.parse("a,b,c");
        final Map<String, String> map = null;
        final Map<String, String> result = record.putIn(map);
        assertNotNull(result);
        assertEquals(3, result.size());
        assertEquals("a", result.get("0"));
        assertEquals("b", result.get("1"));
        assertEquals("c", result.get("2"));
    }

    @Test
    void testPutInPartial() {
        final CSVRecord record = CSVRecord.parse("a,b,c");
        final Map<String, String> map = new HashMap<>();
        map.put("0", "A");
        map.put("2", "C");
        final Map<String, String> result = record.putIn(map);
        assertEquals(map, result);
        assertEquals(3, map.size());
        assertEquals("A", map.get("0"));
        assertEquals("b", map.get("1"));
        assertEquals("C", map.get("2"));
    }

    @Test
    void testPutInPartialNull() {
        final CSVRecord record = CSVRecord.parse("a,b,c");
        final Map<String, String> map = new HashMap<>();
        map.put("0", null);
        map.put("2", null);
        final Map<String, String> result = record.putIn(map);
        assertEquals(map, result);
        assertEquals(3, map.size());
        assertNull(map.get("0"));
        assertEquals("b", map.get("1"));
        assertNull(map.get("2"));
    }

    @Test
    void testPutInPartialOverride() {
        final CSVRecord record = CSVRecord.parse("a,b,c");
        final Map<String, String> map = new HashMap<>();
        map.put("0", "A");
        map.put("1", "B");
        map.put("2", "C");
        final Map<String, String> result = record.putIn(map);
        assertEquals(map, result);
        assertEquals(3, map.size());
        assertEquals("A", map.get("0"));
        assertEquals("B", map.get("1"));
        assertEquals("C", map.get("2"));
    }

    @Test
    void testPutInSize0() {
        final CSVRecord record = CSVRecord.parse("");
        final Map<String, String> map = new HashMap<>();
        final Map<String, String> result = record.putIn(map);
        assertEquals(map, result);
        assertTrue(map.isEmpty());
    }
}
