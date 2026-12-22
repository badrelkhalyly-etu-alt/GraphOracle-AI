package org.apache.commons.lang3;

import org.junit.Test;
import static org.junit.Assert.*;

public class ClassUtilsLLMTest {

    @Test
    public void testToClassWithNullArray() {
        Class<?>[] result = ClassUtils.toClass(null);
        assertNull("Expected null for null input array", result);
    }

    @Test
    public void testToClassWithEmptyArray() {
        Class<?>[] result = ClassUtils.toClass(new Object[0]);
        assertArrayEquals("Expected empty array", ArrayUtils.EMPTY_CLASS_ARRAY, result);
    }

    @Test
    public void testToClassWithNonEmptyArray() {
        Object[] objects = new Object[2];
        objects[0] = new String("test");
        objects[1] = new Integer(123);
        Class<?>[] result = ClassUtils.toClass(objects);
        assertNotNull("Expected non-null result", result);
        assertEquals("Expected String class", String.class, result[0]);
        assertEquals("Expected Integer class", Integer.class, result[1]);
    }

    @Test
    public void testToClassWithArrayContainingNull() {
        Object[] objects = new Object[2];
        objects[0] = new String("test");
        objects[1] = null;
        Class<?>[] result = ClassUtils.toClass(objects);
        assertNotNull("Expected non-null result", result);
        assertEquals("Expected String class", String.class, result[0]);
        assertNull("Expected null class", result[1]);
    }
}
