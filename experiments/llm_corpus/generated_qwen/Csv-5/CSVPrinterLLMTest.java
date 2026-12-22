package org.apache.commons.csv;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertTrue;

import java.io.StringWriter;
import java.io.IOException;

import org.junit.Before;
import org.junit.Test;

public class CSVPrinterLLMTest {

    private StringWriter writer;
    private CSVFormat format;
    private CSVPrinter printer;

    @Before
    public void setUp() throws Exception {
        writer = new StringWriter();
        format = CSVFormat.DEFAULT.withRecordSeparator("\n");
        printer = new CSVPrinter(writer, format);
    }

    @Test
    public void testPrintlnDefaultRecordSeparator() throws IOException {
        printer.println();
        assertEquals("\n", writer.toString());
    }

    @Test
    public void testPrintlnCustomRecordSeparator() throws IOException {
        CSVFormat customFormat = CSVFormat.DEFAULT.withRecordSeparator(";");
        CSVPrinter customPrinter = new CSVPrinter(writer, customFormat);
        customPrinter.println();
        assertEquals(";\n", writer.toString());
    }

    @Test
    public void testNewRecordFlagAfterPrintln() throws IOException {
        printer.println();
        assertTrue(printer.isFlushed());
    }

    @Test(expected = IOException.class)
    public void testPrintlnThrowsIOException() throws IOException {
        writer.close(); // Close the writer to simulate an IO exception
        printer.println();
    }
}
