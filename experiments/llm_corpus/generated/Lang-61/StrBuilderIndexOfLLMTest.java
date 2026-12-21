package org.apache.commons.lang.text;
import static org.junit.Assert.*;
import org.junit.Test;
public class StrBuilderIndexOfLLMTest {
    @Test public void found() { assertEquals(2, new StrBuilder("abcab").indexOf("ca", 0)); }
    @Test public void fromIndex() { assertEquals(3, new StrBuilder("abcab").indexOf("ab", 1)); }
    @Test public void nullString() { assertEquals(-1, new StrBuilder("abc").indexOf((String) null, 0)); }
    @Test public void emptyString() { assertEquals(1, new StrBuilder("abc").indexOf("", 1)); }
    @Test public void afterDeleteNotFound() {
        StrBuilder sb = new StrBuilder("onetwothree");
        sb.deleteFirst("three");
        assertEquals(-1, sb.indexOf("three", 0));
    }
    @Test public void atEnd() { assertEquals(3, new StrBuilder("abcde").indexOf("de", 0)); }
}
