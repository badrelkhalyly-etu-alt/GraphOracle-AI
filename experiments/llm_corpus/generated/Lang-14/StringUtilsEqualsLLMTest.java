package org.apache.commons.lang3;
import static org.junit.Assert.*;
import org.junit.Test;
public class StringUtilsEqualsLLMTest {
    @Test public void bothNull() { assertTrue(StringUtils.equals(null, null)); }
    @Test public void oneNull() { assertFalse(StringUtils.equals(null, "abc")); }
    @Test public void sameText() { assertTrue(StringUtils.equals("abc", "abc")); }
    @Test public void caseSensitive() { assertFalse(StringUtils.equals("abc", "ABC")); }
    @Test public void builderAndStringWithSameCharacters() { assertTrue(StringUtils.equals(new StringBuilder("abc"), "abc")); }
    @Test public void differentLength() { assertFalse(StringUtils.equals("abc", "abcd")); }
}
