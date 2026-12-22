package org.apache.commons.lang;

import static org.junit.Assert.assertEquals;

import java.io.IOException;
import java.io.StringWriter;

import org.junit.Test;

public class EntitiesLLMTest {

    @Test
    public void testEscape() throws IOException {
        StringWriter writer = new StringWriter();
        Entities.escape(writer, "a&b");
        assertEquals("a&amp;b", writer.toString());
    }
}
