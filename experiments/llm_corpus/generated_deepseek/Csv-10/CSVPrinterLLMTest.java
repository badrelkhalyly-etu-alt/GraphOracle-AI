package org.apache.commons.csv;

import org.apache.commons.csv.CSVFormat;
import org.apache.commons.csv.CSVPrinter;
import org.junit.Test;

import java.io.IOException;
import java.io.StringWriter;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertNotNull;

public class CSVPrinterLLMTest {

    @Test(expected = IllegalArgumentException.class)
    public void testCSVPrinterWithNullOut() throws IOException {
        CSVFormat format = CSVFormat.DEFAULT;
        CSVPrinter printer = new CSVPrinter(null, format);
    }

    @Test(expected = IllegalArgumentException.class)
    public void testCSVPrinterWithNullFormat() throws IOException {
        StringWriter out = new StringWriter();
        CSVPrinter printer = new CSVPrinter(out, null);
    }

    @Test
    public void testCSVPrinterWithValidParameters() throws IOException {
        StringWriter out = new StringWriter();
        CSVFormat format = CSVFormat.DEFAULT;
        CSVPrinter printer = new CSVPrinter(out, format);

        assertNotNull(printer.getOut());
        assertNotNull(printer.getFormat());
        assertEquals(out, printer.getOut());
        assertEquals(format, printer.getFormat());
    }
}
