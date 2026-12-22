package org.apache.commons.lang;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertTrue;

import org.junit.Test;

public class BooleanUtilsLLMTest {

    @Test
    public void testToBoolean_String() {
        assertEquals(true, BooleanUtils.toBoolean("true"));
        assertEquals(true, BooleanUtils.toBoolean("TRUE"));
        assertEquals(true, BooleanUtils.toBoolean("tRUe"));
        assertEquals(true, BooleanUtils.toBoolean("on"));
        assertEquals(true, BooleanUtils.toBoolean("yes"));
        assertEquals(false, BooleanUtils.toBoolean("false"));
        assertEquals(false, BooleanUtils.toBoolean("x gti"));
        assertEquals(false, BooleanUtils.toBoolean(null));
    }

    @Test
    public void testToBooleanDefaultIfNull_String_Boolean() {
        assertEquals(true, BooleanUtils.toBooleanDefaultIfNull("true", false));
        assertEquals(true, BooleanUtils.toBooleanDefaultIfNull("TRUE", false));
        assertEquals(true, BooleanUtils.toBooleanDefaultIfNull("tRUe", false));
        assertEquals(true, BooleanUtils.toBooleanDefaultIfNull("on", false));
        assertEquals(true, BooleanUtils.toBooleanDefaultIfNull("yes", false));
        assertEquals(false, BooleanUtils.toBooleanDefaultIfNull("false", false));
        assertEquals(false, BooleanUtils.toBooleanDefaultIfNull("x gti", false));
        assertEquals(false, BooleanUtils.toBooleanDefaultIfNull(null, false));
        assertEquals(true, BooleanUtils.toBooleanDefaultIfNull(null, true));
    }

    @Test
    public void testToBooleanObject_String() {
        assertEquals(Boolean.TRUE, BooleanUtils.toBooleanObject("true"));
        assertEquals(Boolean.TRUE, BooleanUtils.toBooleanObject("TRUE"));
        assertEquals(Boolean.TRUE, BooleanUtils.toBooleanObject("tRUe"));
        assertEquals(Boolean.TRUE, BooleanUtils.toBooleanObject("on"));
        assertEquals(Boolean.TRUE, BooleanUtils.toBooleanObject("yes"));
        assertEquals(Boolean.FALSE, BooleanUtils.toBooleanObject("false"));
        assertEquals(null, BooleanUtils.toBooleanObject(null));
    }

    @Test
    public void testToBooleanObject_String_Boolean() {
        assertEquals(Boolean.TRUE, BooleanUtils.toBooleanObject("true", Boolean.FALSE));
        assertEquals(Boolean.TRUE, BooleanUtils.toBooleanObject("TRUE", Boolean.FALSE));
        assertEquals(Boolean.TRUE, BooleanUtils.toBooleanObject("tRUe", Boolean.FALSE));
        assertEquals(Boolean.TRUE, BooleanUtils.toBooleanObject("on", Boolean.FALSE));
        assertEquals(Boolean.TRUE, BooleanUtils.toBooleanObject("yes", Boolean.FALSE));
        assertEquals(Boolean.FALSE, BooleanUtils.toBooleanObject("false", Boolean.FALSE));
        assertEquals(null, BooleanUtils.toBooleanObject(null, Boolean.FALSE));
        assertEquals(Boolean.TRUE, BooleanUtils.toBooleanObject(null, Boolean.TRUE));
    }

    @Test
    public void testToBooleanObject_String_String() {
        assertEquals(Boolean.TRUE, BooleanUtils.toBooleanObject("true", "on", "yes"));
        assertEquals(Boolean.TRUE, BooleanUtils.toBooleanObject("TRUE", "on", "yes"));
        assertEquals(Boolean.TRUE, BooleanUtils.toBooleanObject("tRUe", "on", "yes"));
        assertEquals(Boolean.TRUE, BooleanUtils.toBooleanObject("on", "on", "yes"));
        assertEquals(Boolean.TRUE, BooleanUtils.toBooleanObject("yes", "on", "yes"));
        assertEquals(Boolean.FALSE, BooleanUtils.toBooleanObject("false", "on", "yes"));
        assertEquals(null, BooleanUtils.toBooleanObject(null, "on", "yes"));
        assertEquals(null, BooleanUtils.toBooleanObject("no", "on", "yes"));
    }

    @Test
    public void testToBooleanObject_String_String_Boolean() {
        assertEquals(Boolean.TRUE, BooleanUtils.toBooleanObject("true", "on", "yes", Boolean.FALSE));
        assertEquals(Boolean.TRUE, BooleanUtils.toBooleanObject("TRUE", "on", "yes", Boolean.FALSE));
        assertEquals(Boolean.TRUE, BooleanUtils.toBooleanObject("tRUe", "on", "yes", Boolean.FALSE));
        assertEquals(Boolean.TRUE, BooleanUtils.toBooleanObject("on", "on", "yes", Boolean.FALSE));
        assertEquals(Boolean.TRUE, BooleanUtils.toBooleanObject("yes", "on", "yes", Boolean.FALSE));
        assertEquals(Boolean.FALSE, BooleanUtils.toBooleanObject("false", "on", "yes", Boolean.FALSE));
        assertEquals(null, BooleanUtils.toBooleanObject(null, "on", "yes", Boolean.FALSE));
        assertEquals(Boolean.TRUE, BooleanUtils.toBooleanObject(null, "on", "yes", Boolean.TRUE));
        assertEquals(null, BooleanUtils.toBooleanObject("no", "on", "yes", Boolean.FALSE));
    }

    @Test
    public void testToBoolean_String_String_String() {
        assertTrue(BooleanUtils.toBoolean("true", "on", "yes", "foo"));
        assertTrue(BooleanUtils.toBoolean("TRUE", "on", "yes", "foo"));
        assertTrue(BooleanUtils.toBoolean("tRUe", "on", "yes", "foo"));
        assertTrue(BooleanUtils.toBoolean("on", "on", "yes", "foo"));
        assertTrue(BooleanUtils.toBoolean("yes", "on", "yes", "foo"));
        assertFalse(BooleanUtils.toBoolean("false", "on", "yes", "foo"));
        assertFalse(BooleanUtils.toBoolean("foo", "on", "yes", "foo"));
    }

    @Test
    public void testToBoolean_String_String_String_Boolean() {
        assertTrue(BooleanUtils.toBoolean("true", "on", "yes", "foo", false));
        assertTrue(BooleanUtils.toBoolean("TRUE", "on", "yes", "foo", false));
        assertTrue(BooleanUtils.toBoolean("tRUe", "on", "yes", "foo", false));
        assertTrue(BooleanUtils.toBoolean("on", "on", "yes", "foo", false));
        assertTrue(BooleanUtils.toBoolean("yes", "on", "yes", "foo", false));
        assertFalse(BooleanUtils.toBoolean("false", "on", "yes", "foo", false));
        assertFalse(BooleanUtils.toBoolean("foo", "on", "yes", "foo", false));
        assertTrue(BooleanUtils.toBoolean("foo", "on", "yes", "foo", true));
    }
}
