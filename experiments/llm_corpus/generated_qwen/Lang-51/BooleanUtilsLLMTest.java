package org.apache.commons.lang;

import junit.framework.TestCase;

public class BooleanUtilsLLMTest extends TestCase {

    public void testToBoolean() {
        assertFalse(BooleanUtils.toBoolean(null));
        assertTrue(BooleanUtils.toBoolean("true"));
        assertTrue(BooleanUtils.toBoolean("TRUE"));
        assertTrue(BooleanUtils.toBoolean("tRUe"));
        assertTrue(BooleanUtils.toBoolean("on"));
        assertTrue(BooleanUtils.toBoolean("yes"));
        assertFalse(BooleanUtils.toBoolean("false"));
        assertFalse(BooleanUtils.toBoolean("x gti"));
    }

}
