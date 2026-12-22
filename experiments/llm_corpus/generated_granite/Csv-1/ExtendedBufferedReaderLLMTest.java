package org.apache.commons.csv;

import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.AfterEach;
import static org.junit.jupiter.api.Assertions.*;

import java.io.StringReader;
import java.io.IOException;

public class ExtendedBufferedReaderLLMTest {
    private ExtendedBufferedReader reader;

    @BeforeEach
    public void setUp() {
        reader = new ExtendedBufferedReader(new StringReader("line1\nline2\nline3"));
    }

    @AfterEach
    public void tearDown() {
        reader.close();
    }

    @Test
    public void testRead() throws IOException {
        assertEquals('l', reader.read());
        assertEquals('i', reader.read());
        assertEquals('n', reader.read());
        assertEquals('e', reader.read());
        assertEquals('1', reader.read());
        assertEquals('\n', reader.read());
        assertEquals('l', reader.read());
        assertEquals('i', reader.read());
        assertEquals('n', reader.read());
        assertEquals('e', reader.read());
        assertEquals('2', reader.read());
        assertEquals('\n', reader.read());
        assertEquals('l', reader.read());
        assertEquals('i', reader.read());
        assertEquals('n', reader.read());
        assertEquals('e', reader.read());
        assertEquals('3', reader.read());
        assertEquals(-1, reader.read());
    }

    @Test
    public void testReadLine() throws IOException {
        assertEquals("line1", reader.readLine());
        assertEquals("line2", reader.readLine());
        assertEquals("line3", reader.readLine());
        assertNull(reader.readLine());
    }

    @Test
    public void testLineCounter() throws IOException {
        assertEquals(0, reader.lineCounter());
        reader.readLine();
        assertEquals(1, reader.lineCounter());
        reader.readLine();
        assertEquals(2, reader.lineCounter());
        reader.readLine();
        assertEquals(3, reader.lineCounter());
        reader.readLine();
        assertEquals(3, reader.lineCounter());
    }
}
