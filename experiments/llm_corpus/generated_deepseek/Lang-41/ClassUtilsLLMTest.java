package org.apache.commons.lang;

import org.junit.Test;
import static org.junit.Assert.*;

public class ClassUtilsLLMTest {

    @Test
    public void testGetShortClassName() {
        // Test with a normal class name
        assertEquals("ClassUtilsLLMTest", ClassUtils.getShortClassName(ClassUtilsLLMTest.class.getName()));

        // Test with a class name with package
        assertEquals("ClassUtils", ClassUtils.getShortClassName(ClassUtils.class.getName()));

        // Test with a class name with inner class
        assertEquals("ClassUtilsLLM", ClassUtils.getShortClassName(org.apache.commons.lang.ClassUtilsLLM.class.getName()));

        // Test with a null class name
        assertNull(ClassUtils.getShortClassName(null));

        // Test with an empty class name
        assertEquals("", ClassUtils.getShortClassName(""));

        // Test with a class name without package
        assertEquals("ClassUtilsLLMTest", ClassUtils.getShortClassName("ClassUtilsLLMTest"));
    }
}
