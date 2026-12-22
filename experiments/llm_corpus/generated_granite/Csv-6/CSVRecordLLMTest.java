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
        assertEquals(3, result.size());
        assertEquals("a", result.get("0"));
        assertEquals("b", result.get("1"));
        assertEquals("c", result.get("2"));
    }

    @Test
    void testPutInEmpty() {
        final CSVRecord record = CSVRecord.parse("");
        final Map<String, String> map = new HashMap<>();
        final Map<String, String> result = record.putIn(map);
        assertEquals(map, result);
        assertTrue(result.isEmpty());
    }

    @Test
    void testPutInNull() {
        final CSVRecord record = CSVRecord.parse("a,b,c");
        final Map<String, String> result = record.putIn(null);
        assertNotNull(result);
        assertEquals(3, result.size());
        assertEquals("a", result.get("0"));
        assertEquals("b", result.get("1"));
        assertEquals("c", result.get("2"));
    }

    @Test
    void testPutInNullMap() {
        final CSVRecord record = CSVRecord.parse("a,b,c");
        final Map<String, String> result = record.putIn(null);
        assertNotNull(result);
        assertEquals(3, result.size());
        assertEquals("a", result.get("0"));
        assertEquals("b", result.get("1"));
        assertEquals("c", result.get("2"));
    }

    @Test
    void testPutInWithNullKey() {
        final CSVRecord record = CSVRecord.parse("a,b,c");
        final Map<String, String> map = new HashMap<>();
        map.put(null, "x");
        final Map<String, String> result = record.putIn(map);
        assertEquals(map, result);
        assertEquals(3, result.size());
        assertEquals("a", result.get("0"));
        assertEquals("b", result.get("1"));
        assertEquals("c", result.get("2"));
        assertEquals("x", result.get(null));
    }

    @Test
    void testPutInWithNullValue() {
        final CSVRecord record = CSVRecord.parse("a,b,c");
        final Map<String, String> map = new HashMap<>();
        map.put("x", null);
        final Map<String, String> result = record.putIn(map);
        assertEquals(map, result);
        assertEquals(3, result.size());
        assertEquals("a", result.get("0"));
        assertEquals("b", result.get("1"));
        assertEquals("c", result.get("2"));
        assertNull(result.get("x"));
    }
}
