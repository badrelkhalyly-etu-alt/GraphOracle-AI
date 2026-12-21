package org.apache.commons.lang;
import static org.junit.Assert.*;
import org.junit.Test;
public class ClassUtilsShortNameLLMTest {
    @Test public void simpleName() { assertEquals("String", ClassUtils.getShortClassName("java.lang.String")); }
    @Test public void innerClass() { assertEquals("Map.Entry", ClassUtils.getShortClassName("java.util.Map$Entry")); }
    @Test public void emptyName() { assertEquals("", ClassUtils.getShortClassName("")); }
    @Test public void nullName() { assertEquals("", ClassUtils.getShortClassName((String) null)); }
    @Test public void noPackage() { assertEquals("Foo", ClassUtils.getShortClassName("Foo")); }
    @Test public void objectArrayEncoding() { assertEquals("String[]", ClassUtils.getShortClassName("[Ljava.lang.String;")); }
}
