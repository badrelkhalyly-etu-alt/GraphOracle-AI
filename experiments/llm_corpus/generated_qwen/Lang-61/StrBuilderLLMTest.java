package org.apache.commons.lang.text;

import static org.junit.Assert.*;
import org.junit.Test;

public class StrBuilderLLMTest {

    @Test
    public void testIndexOf_NullString() {
        StrBuilder sb = new StrBuilder("Hello World");
        assertEquals(-1, sb.indexOf(null));
    }

    @Test
    public void testIndexOf_EmptyString() {
        StrBuilder sb = new StrBuilder("Hello World");
        assertEquals(0, sb.indexOf(""));
    }

    @Test
    public void testIndexOf_SingleChar() {
        StrBuilder sb = new StrBuilder("Hello World");
        assertEquals(6, sb.indexOf('W'));
    }

    @Test
    public void testIndexOf_MultiChar() {
        StrBuilder sb = new StrBuilder("Hello World");
        assertEquals(6, sb.indexOf("World"));
    }

    @Test
    public void testIndexOf_StartIndex_LargerThanSize() {
        StrBuilder sb = new StrBuilder("Hello World");
        assertEquals(-1, sb.indexOf("World", 12));
    }

    @Test
    public void testIndexOf_StartIndex_Negative() {
        StrBuilder sb = new StrBuilder("Hello World");
        assertEquals(0, sb.indexOf("Hello", -5));
    }

    @Test
    public void testIndexOf_NotFound() {
        StrBuilder sb = new StrBuilder("Hello World");
        assertEquals(-1, sb.indexOf("Universe"));
    }

    @Test
    public void testIndexOf_PartialMatch() {
        StrBuilder sb = new StrBuilder("Hello World");
        assertEquals(-1, sb.indexOf("o Wor"));
    }

    @Test
    public void testIndexOf_ExactMatch() {
        StrBuilder sb = new StrBuilder("Hello World");
        assertEquals(6, sb.indexOf("World"));
    }

    @Test
    public void testIndexOf_EmptyStringBuilder() {
        StrBuilder sb = new StrBuilder();
        assertEquals(-1, sb.indexOf("Hello"));
    }

    @Test
    public void testIndexOf_StringLongerThanBuffer() {
        StrBuilder sb = new StrBuilder("Hello");
        assertEquals(-1, sb.indexOf("Hello World"));
    }
}
