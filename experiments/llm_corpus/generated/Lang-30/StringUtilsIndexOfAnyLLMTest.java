package org.apache.commons.lang3;
import static org.junit.Assert.*;
import org.junit.Test;
public class StringUtilsIndexOfAnyLLMTest {
    @Test public void nullInput() { assertEquals(-1, StringUtils.indexOfAny(null, new char[] {'a'})); }
    @Test public void emptySearch() { assertEquals(-1, StringUtils.indexOfAny("abc", new char[0])); }
    @Test public void firstChar() { assertEquals(0, StringUtils.indexOfAny("zzabyycdxx", new char[] {'z', 'a'})); }
    @Test public void middleChar() { assertEquals(3, StringUtils.indexOfAny("zzabyycdxx", new char[] {'b', 'y'})); }
    @Test public void notFound() { assertEquals(-1, StringUtils.indexOfAny("aba", new char[] {'z'})); }
    @Test public void supplementaryCharacter() {
        String s = "a\uD840\uDC00b";
        assertEquals(1, StringUtils.indexOfAny(s, "\uD840\uDC00".toCharArray()));
    }
}
