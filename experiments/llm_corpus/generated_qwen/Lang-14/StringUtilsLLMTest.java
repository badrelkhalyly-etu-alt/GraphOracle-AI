package org.apache.commons.lang3;

import org.junit.Test;
import static org.junit.Assert.*;

public class StringUtilsLLMTest {

    @Test
    public void testEqualsBothNull() {
        assertTrue(StringUtils.equals(null, null));
    }

    @Test
    public void testEqualsFirstNull() {
        assertFalse(StringUtils.equals(null, "abc"));
    }

    @Test
    public void testEqualsSecondNull() {
        assertFalse(StringUtils.equals("abc", null));
    }

    @Test
    public void testEqualsBothNonNullEqual() {
        assertTrue(StringUtils.equals("abc", "abc"));
    }

    @Test
    public void testEqualsBothNonNullNotEqual() {
        assertFalse(StringUtils.equals("abc", "ABC"));
    }
}
