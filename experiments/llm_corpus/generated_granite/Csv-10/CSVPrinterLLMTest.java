package org.apache.commons.csv;

import org.apache.commons.csv.CSVFormat;
import org.apache.commons.csv.CSVPrinter;
import org.junit.Assert;
import org.junit.Test;

import java.io.IOException;

public class CSVPrinterLLMTest {

    @Test
    public void testCreatePrinter() throws IOException {
        Appendable out = new StringBuilder();
        CSVFormat format = CSVFormat.DEFAULT;
        CSVPrinter printer = new CSVPrinter(out, format);
        Assert.assertNotNull(printer);
    }

    @Test(expected = IllegalArgumentException.class)
    public void testCreatePrinterWithNullAppendable() throws IOException {
        Appendable out = null;
        CSVFormat format = CSVFormat.DEFAULT;
        new CSVPrinter(out, format);
    }

    @Test(expected = IllegalArgumentException.class)
    public void testCreatePrinterWithNullFormat() throws IOException {
        Appendable out = new StringBuilder();
        CSVFormat format = null;
        new CSVPrinter(out, format);
    }

    @Test(expected = IllegalArgumentException.class)
    public void testCreatePrinterWith inconsistentFormat() throws IOException {
        Appendable out = new StringBuilder();
        CSVFormat format = CSVFormat.DEFAULT.withDelimiter(';');
        new CSVPrinter(out, format);
    }
}
