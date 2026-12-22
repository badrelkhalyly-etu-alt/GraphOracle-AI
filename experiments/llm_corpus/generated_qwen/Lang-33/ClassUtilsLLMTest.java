package org.apache.commons.lang3;

import org.junit.Test;
import java.util.Arrays;

import static org.junit.Assert.*;

public class ClassUtilsLLMTest {

    @Test
    public void testToClassWithNullInput() {
        Class<?>[] result = ClassUtils.toClass(null);
        assertNull("Result should be null when input is null", result);
    }

    @Test
    public void testToClassWithEmptyArray() {
        Class<?>[] result = ClassUtils.toClass(new Object[0]);
        assertArrayEquals("Result should be empty array when input is empty", ArrayUtils.EMPTY_CLASS_ARRAY, result);
    }

    @Test
    public void testToClassWithNonEmptyArray() {
        Object[] input = { "Hello", 123, true };
        Class<?>[] expectedOutput = { String.class, Integer.class, Boolean.class };
        Class<?>[] result = ClassUtils.toClass(input);
        assertArrayEquals("Result should match the expected output", expectedOutput, result);
    }

    @Test
    public void testToClassWithNullElements() {
        Object[] input = { "Hello", null, true };
        Class<?>[] expectedOutput = { String.class, null, Boolean.class };
        Class<?>[] result = ClassUtils.toClass(input);
        assertArrayEquals("Result should handle null elements correctly", expectedOutput, result);
    }
}
