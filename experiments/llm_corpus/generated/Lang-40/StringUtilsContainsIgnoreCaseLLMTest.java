package org.apache.commons.lang;
import static org.junit.Assert.*;
import org.junit.Test;
public class StringUtilsContainsIgnoreCaseLLMTest {
    @Test public void nullString() { assertFalse(StringUtils.containsIgnoreCase(null, "a")); }
    @Test public void nullSearch() { assertFalse(StringUtils.containsIgnoreCase("abc", null)); }
    @Test public void emptyInEmpty() { assertTrue(StringUtils.containsIgnoreCase("", "")); }
    @Test public void upperSearch() { assertTrue(StringUtils.containsIgnoreCase("abc", "A")); }
    @Test public void absent() { assertFalse(StringUtils.containsIgnoreCase("abc", "Z")); }
    @Test public void mixedCase() { assertTrue(StringUtils.containsIgnoreCase("Hello World", "WORLD")); }
}
