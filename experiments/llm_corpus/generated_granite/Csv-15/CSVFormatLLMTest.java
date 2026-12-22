package org.apache.commons.csv;

import static org.junit.Assert.assertEquals;

import java.io.IOException;

import org.junit.Test;

public class CSVFormatLLMTest {

    @Test
    public void testPrintAndQuote() throws IOException {
        final Appendable out = new StringBuilder();
        CSVFormat.RFC4180.printAndQuote(null, "foo,bar", 0, 7, out, false);
        assertEquals("\"foo,bar\"", out.toString());
    }
}
