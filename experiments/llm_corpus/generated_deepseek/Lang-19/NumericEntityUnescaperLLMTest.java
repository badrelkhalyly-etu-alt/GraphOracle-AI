package org.apache.commons.lang3.text.translate;

import org.junit.Test;
import static org.junit.Assert.*;

public class NumericEntityUnescaperLLMTest {

    @Test
    public void testTranslate() {
        NumericEntityUnescaper unescaper = new NumericEntityUnescaper();
        StringWriter writer = new StringWriter();

        // Test decimal entity
        int translated = unescaper.translate("&#65;", 0, writer);
        assertEquals(5, translated);
        assertEquals("A", writer.toString());

        // Test hexadecimal entity
        writer.getBuffer().setLength(0);
        translated = unescaper.translate("&#x41;", 0, writer);
        assertEquals(6, translated);
        assertEquals("A", writer.toString());

        // Test entity with value greater than 0xFFFF
        writer.getBuffer().setLength(0);
        translated = unescaper.translate("&#12345;", 0, writer);
        assertEquals(8, translated);
        assertEquals("\uD801\uDC35", writer.toString());

        // Test entity with invalid value
        writer.getBuffer().setLength(0);
        translated = unescaper.translate("&#abc;", 0, writer);
        assertEquals(0, translated);
        assertEquals("", writer.toString());

        // Test entity without semicolon
        writer.getBuffer().setLength(0);
        translated = unescaper.translate("&#123", 0, writer);
        assertEquals(0, translated);
        assertEquals("", writer.toString());
    }
}
