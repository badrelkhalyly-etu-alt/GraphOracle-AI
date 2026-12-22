package org.apache.commons.codec.binary;

import org.junit.Test;
import static org.junit.Assert.*;

public class StringUtilsLLMTest {

    @Test
    public void testEquals_BothNull() {
        assertTrue(StringUtils.equals(null, null));
    }

    @Test
    public void testEquals_FirstNull() {
        assertFalse(StringUtils.equals(null, "abc"));
    }

    @Test
    public void testEquals_SecondNull() {
        assertFalse(StringUtils.equals("abc", null));
    }

    @Test
    public void testEquals_EqualStrings() {
        assertTrue(StringUtils.equals("abc", "abc"));
    }

    @Test
    public void testEquals_DifferentStrings() {
        assertFalse(StringUtils.equals("abc", "ABC"));
    }
}
