package org.apache.commons.csv;

import java.io.IOException;
import java.io.StringReader;
import org.junit.Before;
import org.junit.Test;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertTrue;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertNull;
import static org.junit.Assert.assertNotNull;

public class ExtendedBufferedReaderLLMTest {

    private ExtendedBufferedReader reader;

    @Before
    public void setUp() {
        String input = "Hello\nWorld\r\nThis is a test.";
        reader = new ExtendedBufferedReader(new StringReader(input));
    }

    @Test
    public void testReadSingleCharacter() throws IOException {
        assertEquals('H', reader.read());
        assertEquals('e', reader.read());
        assertEquals('l', reader.read());
        assertEquals('l', reader.read());
        assertEquals('o', reader.read());
        assertEquals('\n', reader.read());
        assertEquals('W', reader.read());
        assertEquals('o', reader.read());
        assertEquals('r', reader.read());
        assertEquals('l', reader.read());
        assertEquals('d', reader.read());
        assertEquals('\r', reader.read());
        assertEquals('\n', reader.read());
        assertEquals('T', reader.read());
        assertEquals('h', reader.read());
        assertEquals('i', reader.read());
        assertEquals('s', reader.read());
        assertEquals(' ', reader.read());
        assertEquals('i', reader.read());
        assertEquals('s', reader.read());
        assertEquals(' ', reader.read());
        assertEquals('a', reader.read());
        assertEquals(' ', reader.read());
        assertEquals('t', reader.read());
        assertEquals('e', reader.read());
        assertEquals('s', reader.read());
        assertEquals('t', reader.read());
        assertEquals('.', reader.read());
        assertEquals(-1, reader.read()); // End of stream
    }

    @Test
    public void testReadLineCount() throws IOException {
        while (reader.read() != -1); // Read until end of stream
        assertEquals(3, reader.getLineCounter()); // Three lines: "Hello", "World", "This is a test."
    }

    @Test
    public void testLastChar() throws IOException {
        while (reader.read() != -1); // Read until end of stream
        assertEquals('.', reader.getLastChar()); // Last character read was '.'
    }
}
