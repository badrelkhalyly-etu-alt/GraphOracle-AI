package org.apache.commons.csv;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertNotNull;
import static org.junit.Assert.assertNull;
import static org.junit.Assert.assertTrue;
import static org.junit.Assert.fail;

import java.io.IOException;
import java.io.Reader;
import java.io.StringReader;
import java.util.Arrays;
import java.util.LinkedHashMap;
import java.util.Map;

import org.apache.commons.csv.CSVFormat;
import org.apache.commons.csv.CSVParser;
import org.apache.commons.csv.CSVRecord;
import org.junit.Test;

public class CSVParserLLMTest {

    @Test
    public void testHeader() throws IOException {
        final String csv = "a,b,c\n1,2,3";
        final Reader reader = new StringReader(csv);
        final CSVParser parser = CSVParser.parse(reader, CSVFormat.DEFAULT);
        final Map<String, Integer> header = parser.initializeHeader();
        assertNotNull(header);
        assertEquals(3, header.size());
        assertTrue(header.containsKey("a"));
        assertTrue(header.containsKey("b"));
        assertTrue(header.containsKey("c"));
        assertEquals(0, (int) header.get("a"));
        assertEquals(1, (int) header.get("b"));
        assertEquals(2, (int) header.get("c"));
    }

    @Test
    public void testHeaderWithEmptyHeader() throws IOException {
        final String csv = "a,b,c\n1,2,3";
        final Reader reader = new StringReader(csv);
        final CSVParser parser = CSVParser.parse(reader, CSVFormat.DEFAULT.withHeader());
        final Map<String, Integer> header = parser.initializeHeader();
        assertNotNull(header);
        assertEquals(3, header.size());
        assertTrue(header.containsKey("a"));
        assertTrue(header.containsKey("b"));
        assertTrue(header.containsKey("c"));
        assertEquals(0, (int) header.get("a"));
        assertEquals(1, (int) header.get("b"));
        assertEquals(2, (int) header.get("c"));
    }

    @Test
    public void testHeaderWithEmptyHeaderAndSkipHeaderRecord() throws IOException {
        final String csv = "a,b,c\n1,2,3";
        final Reader reader = new StringReader(csv);
        final CSVParser parser = CSVParser.parse(reader, CSVFormat.DEFAULT.withHeader().withSkipHeaderRecord());
        final Map<String, Integer> header = parser.initializeHeader();
        assertNotNull(header);
        assertEquals(3, header.size());
        assertTrue(header.containsKey("a"));
        assertTrue(header.containsKey("b"));
        assertTrue(header.containsKey("c"));
        assertEquals(0, (int) header.get("a"));
        assertEquals(1, (int) header.get("b"));
        assertEquals(2, (int) header.get("c"));
    }

    @Test
    public void testHeaderWithHeaderNames() throws IOException {
        final String csv = "a,b,c\n1,2,3";
        final Reader reader = new StringReader(csv);
        final CSVParser parser = CSVParser.parse(reader, CSVFormat.DEFAULT.withHeader("A", "B", "C"));
        final Map<String, Integer> header = parser.initializeHeader();
        assertNotNull(header);
        assertEquals(3, header.size());
        assertTrue(header.containsKey("A"));
        assertTrue(header.containsKey("B"));
        assertTrue(header.containsKey("C"));
        assertEquals(0, (int) header.get("A"));
        assertEquals(1, (int) header.get("B"));
        assertEquals(2, (int) header.get("C"));
    }

    @Test
    public void testHeaderWithHeaderNamesAndSkipHeaderRecord() throws IOException {
        final String csv = "a,b,c\n1,2,3";
        final Reader reader = new StringReader(csv);
        final CSVParser parser = CSVParser.parse(reader, CSVFormat.DEFAULT.withHeader("A", "B", "C").withSkipHeaderRecord());
        final Map<String, Integer> header = parser.initializeHeader();
        assertNotNull(header);
        assertEquals(3, header.size());
        assertTrue(header.containsKey("A"));
        assertTrue(header.containsKey("B"));
        assertTrue(header.containsKey("C"));
        assertEquals(0, (int) header.get("A"));
        assertEquals(1, (int) header.get("B"));
        assertEquals(2, (int) header.get("C"));
    }

    @Test
    public void testHeaderWithHeaderNamesAndDuplicateHeaderName() {
        try {
            CSVParser.parse("a,b,c\n1,2,3", CSVFormat.DEFAULT.withHeader("A", "B", "A"));
            fail("Expected IllegalArgumentException");
        } catch (final IllegalArgumentException e) {
            assertTrue(e.getMessage().startsWith("The header contains a duplicate name: \"A\" in [A, B, A]"));
        }
    }

    @Test
    public void testHeaderWithHeaderNamesAndEmptyHeaderName() {
        try {
            CSVParser.parse("a,b,c\n1,2,3", CSVFormat.DEFAULT.withHeader("A", "B", ""));
            fail("Expected IllegalArgumentException");
        } catch (final IllegalArgumentException e) {
            assertTrue(e.getMessage().startsWith("The header contains a duplicate name: \"\" in [A, B, ]"));
        }
    }

    @Test
    public void testHeaderWithHeaderNamesAndEmptyHeaderNameAndIgnoreEmptyHeaderName() throws IOException {
        final String csv = "a,b,c\n1,2,3";
        final Reader reader = new StringReader(csv);
        final CSVParser parser = CSVParser.parse(reader, CSVFormat.DEFAULT.withHeader("A", "B", "").withIgnoreEmptyHeaders());
        final Map<String, Integer> header = parser.initializeHeader();
        assertNotNull(header);
        assertEquals(3, header.size());
        assertTrue(header.containsKey("A"));
        assertTrue(header.containsKey("B"));
        assertTrue(header.containsKey(""));
        assertEquals(0, (int) header.get("A"));
        assertEquals(1, (int) header.get("B"));
        assertEquals(2, (int) header.get(""));
    }

    @Test
    public void testHeaderWithHeaderNamesAndEmptyHeaderNameAndNotIgnoreEmptyHeaderName() {
        try {
            CSVParser.parse("a,b,c\n1,2,3", CSVFormat.DEFAULT.withHeader("A", "B", "").withIgnoreEmptyHeaders(false));
            fail("Expected IllegalArgumentException");
        } catch (final IllegalArgumentException e) {
            assertTrue(e.getMessage().startsWith("The header contains a duplicate name: \"\" in [A, B, ]"));
        }
    }

    @Test
    public void testHeaderWith