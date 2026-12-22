package org.apache.commons.cli;

import org.junit.Test;
import static org.junit.Assert.*;

public class TypeHandlerLLMTest {

    @Test
    public void testCreateNumberWithLong() {
        Number number = TypeHandler.createNumber("1234567890");
        assertNotNull(number);
        assertTrue(number instanceof Long);
        assertEquals(1234567890L, number.longValue());
    }

    @Test
    public void testCreateNumberWithDouble() {
        Number number = TypeHandler.createNumber("123.456");
        assertNotNull(number);
        assertTrue(number instanceof Double);
        assertEquals(123.456, number.doubleValue(), 0.001);
    }

    @Test
    public void testCreateNumberWithInvalidString() {
        Number number = TypeHandler.createNumber("invalid");
        assertNull(number);
    }

    @Test
    public void testCreateNumberWithNull() {
        Number number = TypeHandler.createNumber(null);
        assertNull(number);
    }
}
