package org.apache.commons.csv;

import static org.junit.Assert.*;
import java.io.StringWriter;
import java.io.IOException;
import org.junit.Before;
import org.junit.Test;

public class CSVPrinterLLMTest {

    private StringWriter writer;
    private CSVFormat format;
    private CSVPrinter csvPrinter;

    @Before
    public void setUp() {
        writer = new StringWriter();
        format = CSVFormat.DEFAULT;
    }

    @Test(expected = IllegalArgumentException.class)
    public void testConstructorWithNullOut() throws IOException {
        csvPrinter = new CSVPrinter(null, format);
    }

    @Test(expected = IllegalArgumentException.class)
    public void testConstructorWithNullFormat() throws IOException {
        csvPrinter = new CSVPrinter(writer, null);
    }

    @Test
    public void testConstructorWithValidParameters() throws IOException {
        csvPrinter = new CSVPrinter(writer, format);
        assertNotNull(csvPrinter);
        assertEquals(writer, csvPrinter.getOut());
        assertEquals(format, csvPrinter.getFormat());
    }
}
