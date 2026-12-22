package org.apache.commons.cli;

import static org.junit.Assert.assertEquals;

import java.io.ByteArrayOutputStream;
import java.io.PrintStream;

import org.apache.commons.cli.HelpFormatter;
import org.junit.Test;

public class HelpFormatterLLMTest {

    @Test
    public void testRenderWrappedText() {
        HelpFormatter formatter = new HelpFormatter();
        ByteArrayOutputStream baos = new ByteArrayOutputStream();
        PrintStream ps = new PrintStream(baos);
        formatter.setOptionComparator(null);
        formatter.printHelp(ps, 80, "test", null, null, false);
        assertEquals(
                "test\n" +
                "  -h, --help  show help\n",
                baos.toString());
    }
}
