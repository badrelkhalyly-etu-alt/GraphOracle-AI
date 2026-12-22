package org.apache.commons.lang;

import org.junit.Test;
import static org.junit.Assert.*;

public class BooleanUtilsLLMTest {

    @Test
    public void testToBoolean() {
        assertTrue(BooleanUtils.toBoolean("true"));
        assertTrue(BooleanUtils.toBoolean("TRUE"));
        assertTrue(BooleanUtils.toBoolean("tRUe"));
        assertTrue(BooleanUtils.toBoolean("on"));
        assertTrue(BooleanUtils.toBoolean("yes"));

        assertFalse(BooleanUtils.toBoolean("false"));
        assertFalse(BooleanUtils.toBoolean("x gti"));

        assertFalse(BooleanUtils.toBoolean("ON"));
        assertFalse(BooleanUtils.toBoolean("YES"));
        assertFalse(BooleanUtils.toBoolean("FALSE"));

        assertFalse(BooleanUtils.toBoolean(null));
        assertFalse(BooleanUtils.toBoolean(""));
        assertFalse(BooleanUtils.toBoolean(" "));

        assertFalse(BooleanUtils.toBoolean("abc"));
        assertFalse(BooleanUtils.toBoolean("tru"));
        assertFalse(BooleanUtils.toBoolean("y"));
        assertFalse(BooleanUtils.toBoolean("t"));
    }
}
