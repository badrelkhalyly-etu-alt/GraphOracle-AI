package org.apache.commons.lang3;
import static org.junit.Assert.*;
import org.junit.Test;
public class StringUtilsJoinLLMTest {
    @Test public void nullArray() { assertNull(StringUtils.join((Object[]) null, ';', 0, 1)); }
    @Test public void threeItems() { assertEquals("a;b;c", StringUtils.join(new Object[] {"a", "b", "c"}, ';', 0, 3)); }
    @Test public void subRange() { assertEquals("b;c", StringUtils.join(new Object[] {"a", "b", "c"}, ';', 1, 3)); }
    @Test public void nullsAsEmpty() { assertEquals(";;a", StringUtils.join(new Object[] {null, "", "a"}, ';', 0, 3)); }
    @Test public void emptyRange() { assertEquals("", StringUtils.join(new Object[] {"a"}, ';', 1, 1)); }
    @Test public void firstElementEmptyString() { assertEquals(",x", StringUtils.join(new Object[] {"", "x"}, ',', 0, 2)); }
}
