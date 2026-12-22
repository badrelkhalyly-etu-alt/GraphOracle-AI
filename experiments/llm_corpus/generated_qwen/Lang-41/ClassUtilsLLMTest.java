package org.apache.commons.lang;

import org.junit.Test;
import static org.junit.Assert.*;

public class ClassUtilsLLMTest {

    @Test
    public void testGetShortClassName_NullInput() {
        assertEquals("", ClassUtils.getShortClassName(null));
    }

    @Test
    public void testGetShortClassName_EmptyString() {
        assertEquals("", ClassUtils.getShortClassName(""));
    }

    @Test
    public void testGetShortClassName_SimpleClassName() {
        assertEquals("SimpleClass", ClassUtils.getShortClassName("com.example.SimpleClass"));
    }

    @Test
    public void testGetShortClassName_ArrayType() {
        assertEquals("[Ljava.lang.String;", ClassUtils.getShortClassName("[Ljava.lang.String;"));
    }

    @Test
    public void testGetShortClassName_InnerClass() {
        assertEquals("Outer$Inner", ClassUtils.getShortClassName("com.example.Outer$Inner"));
    }

    @Test
    public void testGetShortClassName_PackageNameOnly() {
        assertEquals("", ClassUtils.getShortClassName("com.example"));
    }

    @Test
    public void testGetShortClassName_MultipleDots() {
        assertEquals("SubPackage.ClassName", ClassUtils.getShortClassName("com.example.SubPackage.ClassName"));
    }

    @Test
    public void testGetShortClassName_NoPackage() {
        assertEquals("NoPackage", ClassUtils.getShortClassName("NoPackage"));
    }
}
