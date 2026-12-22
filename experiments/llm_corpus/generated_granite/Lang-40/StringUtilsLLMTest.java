package org.apache.commons.lang;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertTrue;

import org.junit.Test;

public class StringUtilsLLMTest {

    @Test
    public void testContainsIgnoreCase() {
        String str = "abc";
        String searchStr = "a";
        assertTrue(StringUtils.containsIgnoreCase(str, searchStr));
        searchStr = "z";
        assertFalse(StringUtils.containsIgnoreCase(str, searchStr));
        searchStr = "A";
        assertTrue(StringUtils.containsIgnoreCase(str, searchStr));
        searchStr = "Z";
        assertFalse(StringUtils.containsIgnoreCase(str, searchStr));
        str = null;
        searchStr = "a";
        assertFalse(StringUtils.containsIgnoreCase(str, searchStr));
        str = "abc";
        searchStr = null;
        assertFalse(StringUtils.containsIgnoreCase(str, searchStr));
        str = null;
        searchStr = null;
        assertFalse(StringUtils.containsIgnoreCase(str, searchStr));
    }
}
