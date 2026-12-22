package org.apache.commons.lang3;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertNull;
import static org.junit.Assert.assertTrue;

import org.junit.Test;

public class StringUtilsLLMTest {

    @Test
    public void testJoin() {
        String[] array = {"a", "b", "c"};
        assertEquals("a;b;c", StringUtils.join(array, ';'));
        assertEquals("abc", StringUtils.join(array, null));
        assertEquals(";;a", StringUtils.join(array, ';', 0, 3));
        assertEquals("a;b", StringUtils.join(array, ';', 0, 2));
        assertEquals("b;c", StringUtils.join(array, ';', 1, 3));
        assertEquals("b", StringUtils.join(array, ';', 1, 2));
        assertEquals("", StringUtils.join(array, ';', 1, 1));
        assertEquals("", StringUtils.join(array, ';', 2, 2));
        assertEquals("", StringUtils.join(array, ';', 3, 3));
        assertEquals("", StringUtils.join(array, ';', 0, 0));
        assertEquals("", StringUtils.join(null, ';'));
        assertEquals("", StringUtils.join(new Object[0], ';'));
        assertEquals("", StringUtils.join(new Object[0], null));
    }

    @Test
    public void testJoinNull() {
        String[] array = {null, "", "a"};
        assertEquals(";;a", StringUtils.join(array, ';'));
        assertEquals(";;a", StringUtils.join(array, ';', 0, 3));
        assertEquals(";;a", StringUtils.join(array, ';', 0, 3));
        assertEquals(";;a", StringUtils.join(array, ';', 1, 3));
        assertEquals(";;a", StringUtils.join(array, ';', 2, 3));
        assertEquals(";;a", StringUtils.join(array, ';', 3, 3));
        assertEquals(";;a", StringUtils.join(array, ';', 0, 0));
        assertEquals(";;a", StringUtils.join(array, ';', 0, 1));
        assertEquals(";;a", StringUtils.join(array, ';', 0, 2));
        assertEquals(";;a", StringUtils.join(array, null));
        assertEquals(";;a", StringUtils.join(array, null, 0, 3));
        assertEquals(";;a", StringUtils.join(array, null, 1, 3));
        assertEquals(";;a", StringUtils.join(array, null, 2, 3));
        assertEquals(";;a", StringUtils.join(array, null, 3, 3));
        assertEquals(";;a", StringUtils.join(array, null, 0, 0));
        assertEquals(";;a", StringUtils.join(array, null, 0, 1));
        assertEquals(";;a", StringUtils.join(array, null, 0, 2));
    }

    @Test
    public void testJoinEmpty() {
        String[] array = {null, "", "a"};
        assertEquals("", StringUtils.join(array, ';', 0, 0));
        assertEquals("", StringUtils.join(array, null, 0, 0));
    }

    @Test
    public void testJoinNullArray() {
        assertNull(StringUtils.join(null, ';'));
        assertNull(StringUtils.join(null, ';', 0, 3));
        assertNull(StringUtils.join(null, null));
        assertNull(StringUtils.join(null, null, 0, 3));
    }

    @Test
    public void testJoinInvalid() {
        assertTrue(StringUtils.join(new Object[0], ';', 0, 0).isEmpty());
        assertTrue(StringUtils.join(new Object[0], ';', 0, 1).isEmpty());
        assertTrue(StringUtils.join(new Object[0], ';', 0, 2).isEmpty());
        assertTrue(StringUtils.join(new Object[0], ';', 0, 3).isEmpty());
        assertTrue(StringUtils.join(new Object[0], ';', 1, 1).isEmpty());
        assertTrue(StringUtils.join(new Object[0], ';', 1, 2).isEmpty());
        assertTrue(StringUtils.join(new Object[0], ';', 1, 3).isEmpty());
        assertTrue(StringUtils.join(new Object[0], ';', 2, 2).isEmpty());
        assertTrue(StringUtils.join(new Object[0], ';', 2, 3).isEmpty());
        assertTrue(StringUtils.join(new Object[0], ';', 3, 3).isEmpty());
        assertTrue(StringUtils.join(new Object[0], null, 0, 0).isEmpty());
        assertTrue(StringUtils.join(new Object[0], null, 0, 1).isEmpty());
        assertTrue(StringUtils.join(new Object[0], null, 0, 2).isEmpty());
        assertTrue(StringUtils.join(new Object[0], null, 0, 3).isEmpty());
        assertTrue(StringUtils.join(new Object[0], null, 1, 1).isEmpty());
        assertTrue(StringUtils.join(new Object[0], null, 1, 2).isEmpty());
        assertTrue(StringUtils.join(new Object[0], null, 1, 3).isEmpty());
        assertTrue(StringUtils.join(new Object[0], null, 2, 2).isEmpty());
        assertTrue(StringUtils.join(new Object[0], null, 2, 3).isEmpty());
        assertTrue(StringUtils.join(new Object[0], null, 3, 3).isEmpty());
    }
}
