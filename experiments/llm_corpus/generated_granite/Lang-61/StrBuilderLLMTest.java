package org.apache.commons.lang.text;

import static org.junit.Assert.assertEquals;

import org.junit.Test;

public class StrBuilderLLMTest {

    @Test
    public void testIndexOf() {
        StrBuilder strBuilder = new StrBuilder("Hello, World!");
        assertEquals(0, strBuilder.indexOf("Hello", 0));
        assertEquals(7, strBuilder.indexOf("World", 0));
        assertEquals(-1, strBuilder.indexOf("Foo", 0));
    }
}
