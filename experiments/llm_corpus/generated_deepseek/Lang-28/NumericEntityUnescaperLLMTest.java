package org.apache.commons.lang3.text.translate;

import org.junit.Test;
import org.junit.Assert;

import java.io.IOException;
import java.io.StringWriter;

public class NumericEntityUnescaperLLMTest {

    private NumericEntityUnescaper unescaper = new NumericEntityUnescaper();

    @Test
    public void testTranslateDecimal() throws IOException {
        StringWriter writer = new StringWriter();
        int charsTranslated = unescaper.translate("&#65;", 0, writer);
        Assert.assertEquals(5, charsTranslated);
        Assert.assertEquals("A", writer.toString());
    }

    @Test
    public void testTranslateHexadecimal() throws IOException {
        StringWriter writer = new StringWriter();
        int charsTranslated = unescaper.translate("&#x41;", 0, writer);
        Assert.assertEquals(6, charsTranslated);
        Assert.assertEquals("A", writer.toString());
    }

    @Test
    public void testTranslateInvalidNumber() throws IOException {
        StringWriter writer = new StringWriter();
        int charsTranslated = unescaper.translate("&#xZZ;", 0, writer);
        Assert.assertEquals(0, charsTranslated);
        Assert.assertEquals("", writer.toString());
    }

    @Test
    public void testTranslateNoEntity() throws IOException {
        StringWriter writer = new StringWriter();
        int charsTranslated = unescaper.translate("A", 0, writer);
        Assert.assertEquals(0, charsTranslated);
        Assert.assertEquals("A", writer.toString());
    }
}
