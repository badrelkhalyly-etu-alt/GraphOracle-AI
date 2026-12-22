package org.apache.commons.lang3;

import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertTrue;

import org.apache.commons.lang3.ArrayUtils;
import org.junit.Test;

public class StringUtilsLLMTest {

    @Test
    public void testContainsAny() {
        assertFalse(StringUtils.containsAny(null, null));
        assertFalse(StringUtils.containsAny(null, new char[0]));
        assertFalse(StringUtils.containsAny("", null));
        assertFalse(StringUtils.containsAny("", new char[0]));
        assertFalse(StringUtils.containsAny("zzabyycdxx", null));
        assertFalse(StringUtils.containsAny("zzabyycdxx", new char[0]));
        assertTrue(StringUtils.containsAny("zzabyycdxx", new char[] {'z', 'a'}));
        assertTrue(StringUtils.containsAny("zzabyycdxx", new char[] {'b', 'y'}));
        assertFalse(StringUtils.containsAny("aba", new char[] {'z'}));
    }
}
