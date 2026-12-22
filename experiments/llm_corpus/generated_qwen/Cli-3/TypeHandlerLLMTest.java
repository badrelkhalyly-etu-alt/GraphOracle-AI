package org.apache.commons.cli;

import org.junit.Test;
import static org.junit.Assert.*;

public class TypeHandlerLLMTest {

    @Test
    public void testCreateNumberWithInteger() {
        Number result = TypeHandler.createNumber("123");
        assertNotNull(result);
        assertTrue(result instanceof Long);
        assertEquals(123L, result.longValue());
    }

    @Test
    public void testCreateNumberWithDouble() {
        Number result = TypeHandler.createNumber("123.45");
        assertNotNull(result);
        assertTrue(result instanceof Double);
        assertEquals(123.45, result.doubleValue(), 0.0001);
    }

    @Test
    public void testCreateNumberWithInvalidInput() {
        Number result = TypeHandler.createNumber("abc");
        assertNull(result);
    }

    @Test
    public void testCreateNumberWithEmptyString() {
        Number result = TypeHandler.createNumber("");
        assertNull(result);
    }

    @Test
    public void testCreateNumberWithWhitespace() {
        Number result = TypeHandler.createNumber("   ");
        assertNull(result);
    }
}
