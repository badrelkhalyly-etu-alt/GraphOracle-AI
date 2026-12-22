package org.apache.commons.lang3;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertNull;
import static org.junit.Assert.assertTrue;

import java.util.Arrays;

import org.apache.commons.lang3.ArrayUtils;
import org.junit.Test;

public class ClassUtilsLLMTest {

    @Test
    public void testToClass_ObjectArray() {
        final Object[] array = new Object[] { null, new Object(), new Object() };
        final Class<?>[] classes = ClassUtils.toClass(array);
        assertEquals(3, classes.length);
        assertTrue(Arrays.asList(classes).contains(null));
        assertTrue(Arrays.asList(classes).contains(Object.class));
    }

    @Test
    public void testToClass_ObjectArray_empty() {
        final Object[] array = new Object[0];
        final Class<?>[] classes = ClassUtils.toClass(array);
        assertEquals(0, classes.length);
    }

    @Test
    public void testToClass_ObjectArray_null() {
        final Object[] array = null;
        final Class<?>[] classes = ClassUtils.toClass(array);
        assertNull(classes);
    }
}
