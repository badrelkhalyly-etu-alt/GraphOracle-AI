package org.apache.commons.csv;

import static org.junit.Assert.assertEquals;

import java.io.IOException;
import java.io.StringWriter;

import org.apache.commons.csv.CSVFormat;
import org.apache.commons.csv.CSVPrinter;
import org.junit.Test;

public class CSVPrinterLLMTest {

    @Test
    public void testPrintln() throws IOException {
        final StringWriter sw = new StringWriter();
        final CSVPrinter csvPrinter = new CSVPrinter(sw, CSVFormat.DEFAULT);
        csvPrinter.println();
        assertEquals("\r\n", sw.toString());
    }
}
