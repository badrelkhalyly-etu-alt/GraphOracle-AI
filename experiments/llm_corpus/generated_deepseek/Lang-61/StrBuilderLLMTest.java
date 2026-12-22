package org.apache.commons.lang.text;

import org.junit.Test;
import static org.junit.Assert.*;

public class StrBuilderLLMTest {

    @Test
    public void testIndexOf_nullString() {
        StrBuilder sb = new StrBuilder();
        sb.append("Hello World");
        assertEquals(-1, sb.indexOf(null, 0));
    }

    @Test
    public void testIndexOf_emptyString() {
        StrBuilder sb = new StrBuilder();
        sb.append("Hello World");
        assertEquals(0, sb.indexOf("", 0));
    }

    @Test
    public void testIndexOf_startIndexLessThanZero() {
        StrBuilder sb = new StrBuilder();
        sb.append("Hello World");
        assertEquals(0, sb.indexOf("Hello", -1));
    }

    @Test
    public void testIndexOf_startIndexEqualToSize() {
        StrBuilder sb = new StrBuilder();
        sb.append("Hello World");
        assertEquals(-1, sb.indexOf("Hello", sb.length()));
    }

    @Test
    public void testIndexOf_stringNotFound() {
        StrBuilder sb = new StrBuilder();
        sb.append("Hello World");
        assertEquals(-1, sb.indexOf("Java", 0));
    }

    @Test
    public void testIndexOf_stringFound() {
        StrBuilder sb = new StrBuilder();
        sb.append("Hello Java World");
        assertEquals(6, sb.indexOf("Java", 0));
    }

    @Test
    public void testIndexOf_stringFoundAtStartIndex() {
        StrBuilder sb = new StrBuilder();
        sb.append("Java Hello World");
        assertEquals(0, sb.indexOf("Java", 0));
    }

    @Test
    public void testIndexOf_stringFoundInMiddle() {
        StrBuilder sb = new StrBuilder();
        sb.append("Hello Java World");
        assertEquals(6, sb.indexOf("Java", 3));
    }
}
