package org.apache.commons.lang3.math;

import org.junit.Test;
import static org.junit.Assert.*;

public class NumberUtilsLLMTest {

    @Test
    public void testCreateNumber_Hexadecimal() {
        Number number = NumberUtils.createNumber("0x1234ABCD");
        assertNotNull(number);
        assertEquals(0x1234ABCD, number.longValue());
    }

    @Test
    public void testCreateNumber_Decimal() {
        Number number = NumberUtils.createNumber("1234567890");
        assertNotNull(number);
        assertEquals(1234567890L, number.longValue());
    }

    @Test
    public void testCreateNumber_Float() {
        Number number = NumberUtils.createNumber("1234567890.123456789F");
        assertNotNull(number);
        assertEquals(1234567890.123456789F, number.floatValue(), 0.0001);
    }

    @Test
    public void testCreateNumber_Double() {
        Number number = NumberUtils.createNumber("12345678901234567890.123456789");
        assertNotNull(number);
        assertEquals(12345678901234567890.123456789, number.doubleValue(), 0.0001);
    }

    @Test
    public void testCreateNumber_Long() {
        Number number = NumberUtils.createNumber("9223372036854775807");
        assertNotNull(number);
        assertEquals(9223372036854775807L, number.longValue());
    }

    @Test(expected = NumberFormatException.class)
    public void testCreateNumber_Invalid() {
        NumberUtils.createNumber("invalid");
    }

    @Test(expected = NumberFormatException.class)
    public void testCreateNumber_Blank() {
        NumberUtils.createNumber(" ");
    }

    @Test
    public void testCreateNumber_Null() {
        assertNull(NumberUtils.createNumber(null));
    }
}
