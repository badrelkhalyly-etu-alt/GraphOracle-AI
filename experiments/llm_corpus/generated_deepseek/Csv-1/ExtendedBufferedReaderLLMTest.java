package org.apache.commons.csv;

import org.junit.Test;
import org.junit.Assert;
import java.io.IOException;
import java.io.BufferedReader;
import java.io.StringReader;

public class ExtendedBufferedReaderLLMTest {

    @Test
    public void testRead() throws IOException {
        String testString = "Hello\nWorld";
        BufferedReader reader = new BufferedReader(new StringReader(testString));
        ExtendedBufferedReader extendedReader = new ExtendedBufferedReader(reader);

        // Test first character
        Assert.assertEquals('H', extendedReader.read());
        Assert.assertEquals(1, extendedReader.getLineCounter());
        Assert.assertEquals('H', extendedReader.getLastChar());

        // Test second character
        Assert.assertEquals('e', extendedReader.read());
        Assert.assertEquals(1, extendedReader.getLineCounter());
        Assert.assertEquals('e', extendedReader.getLastChar());

        // Test newline character
        Assert.assertEquals('\n', extendedReader.read());
        Assert.assertEquals(2, extendedReader.getLineCounter());
        Assert.assertEquals('\n', extendedReader.getLastChar());

        // Test end of file
        Assert.assertEquals(-1, extendedReader.read());
        Assert.assertEquals(2, extendedReader.getLineCounter());
        Assert.assertEquals(-1, extendedReader.getLastChar());
    }
}
