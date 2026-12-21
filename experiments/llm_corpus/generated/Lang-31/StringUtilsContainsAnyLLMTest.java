package org.apache.commons.lang3;
import static org.junit.Assert.*;
import org.junit.Test;
public class StringUtilsContainsAnyLLMTest {
    @Test public void nullInput() { assertFalse(StringUtils.containsAny(null, new char[] {'a'})); }
    @Test public void emptyString() { assertFalse(StringUtils.containsAny("", new char[] {'a'})); }
    @Test public void present() { assertTrue(StringUtils.containsAny("zzabyycdxx", new char[] {'z', 'a'})); }
    @Test public void absent() { assertFalse(StringUtils.containsAny("aba", new char[] {'z'})); }
    @Test public void unmatchedHighSurrogate() {
        // the string contains U+20000 (D840 DC00); searching for D840 DC01 must not match
        assertFalse(StringUtils.containsAny("\uD840\uDC00", "\uD840\uDC01".toCharArray()));
    }
}
