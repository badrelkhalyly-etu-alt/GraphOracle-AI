package org.apache.commons.cli;

import static org.junit.Assert.assertEquals;

import java.io.StringWriter;
import java.io.PrintWriter;

import org.junit.Test;

public class HelpFormatterLLMTest {

    @Test
    public void testPrintWrapped() {
        StringWriter sw = new StringWriter();
        PrintWriter pw = new PrintWriter(sw);
        HelpFormatter formatter = new HelpFormatter();
        String text = "Lorem ipsum dolor sit amet, consectetur adipiscing elit. Sed euismod, nisl vel suscipit, est velit bibendum nisl, a bibendum velit mauris vel enim. Nulla facilisi. Sed euismod, nisl vel suscipit, est velit bibendum nisl, a bibendum velit mauris vel enim. Nulla facilisi.";
        formatter.printWrapped(pw, 80, 4, text);
        assertEquals("Lorem ipsum dolor sit amet, consectetur adipiscing elit. Sed euismod,\n" +
                "nisl vel suscipit, est velit bibendum nisl, a bibendum velit mauris\n" +
                "vel enim. Nulla facilisi. Sed euismod, nisl vel suscipit, est velit\n" +
                "bibendum nisl, a bibendum velit mauris vel enim. Nulla facilisi.", sw.toString().trim());
    }
}
