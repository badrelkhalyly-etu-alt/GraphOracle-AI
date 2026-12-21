package org.apache.commons.lang3;
import static org.junit.Assert.*;
import org.junit.Test;
public class ClassUtilsToClassLLMTest {
    @Test public void nullArray() { assertNull(ClassUtils.toClass((Object[]) null)); }
    @Test public void emptyArray() { assertEquals(0, ClassUtils.toClass(new Object[0]).length); }
    @Test public void stringElement() { assertEquals(String.class, ClassUtils.toClass(new Object[] {"a", 1})[0]); }
    @Test public void integerElement() { assertEquals(Integer.class, ClassUtils.toClass(new Object[] {"a", 1})[1]); }
    @Test public void nullElementGivesNullClass() { assertNull(ClassUtils.toClass(new Object[] {"a", null})[1]); }
}
