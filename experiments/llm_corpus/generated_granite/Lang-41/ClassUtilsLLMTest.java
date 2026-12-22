package org.apache.commons.lang;

import org.apache.commons.lang.ClassUtils;
import org.apache.commons.lang.StringUtils;
import org.junit.Test;

import static org.junit.Assert.assertEquals;

public class ClassUtilsLLMTest {

    @Test
    public void test_getShortClassName() {
        assertEquals("String", ClassUtils.getShortClassName("java.lang.String"));
        assertEquals("String[]", ClassUtils.getShortClassName("[java.lang.String"));
        assertEquals("int[]", ClassUtils.getShortClassName("[I"));
        assertEquals("int[][]", ClassUtils.getShortClassName("[[I"));
        assertEquals("java.lang.String[][]", ClassUtils.getShortClassName("[[Ljava.lang.String;"));
        assertEquals("java.lang.String[][]", ClassUtils.getShortClassName("java.lang.String[][]"));
        assertEquals("java.lang.String$1", ClassUtils.getShortClassName("java.lang.String$1"));
        assertEquals("java.lang.String$1[]", ClassUtils.getShortClassName("[Ljava.lang.String$1;"));
        assertEquals("java.lang.String$1[][]", ClassUtils.getShortClassName("[[Ljava.lang.String$1;"));
    }
}
