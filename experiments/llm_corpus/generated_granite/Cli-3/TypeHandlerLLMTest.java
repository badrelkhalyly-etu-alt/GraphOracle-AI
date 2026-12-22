package org.apache.commons.cli;

import org.junit.Test;
import static org.junit.Assert.*;

public class TypeHandlerLLMTest {

    @Test
    public void testCreateNumber() {
        Number number = TypeHandler.createNumber("123");
        assertEquals(123, number.intValue());

        number = TypeHandler.createNumber("123.456");
        assertEquals(123.456, number.doubleValue(), 0.001);

        number = TypeHandler.createNumber("abc");
        assertNull(number);
    }
}
