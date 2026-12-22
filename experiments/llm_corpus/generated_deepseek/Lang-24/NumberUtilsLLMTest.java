package org.apache.commons.lang3.math;

import org.junit.Test;
import static org.junit.Assert.*;

public class NumberUtilsLLMTest {

    @Test
    public void testIsNumber() {
        assertTrue(NumberUtils.isNumber("123"));
        assertTrue(NumberUtils.isNumber("-123"));
        assertTrue(NumberUtils.isNumber("0x123"));
        assertTrue(NumberUtils.isNumber("123.456"));
        assertTrue(NumberUtils.isNumber("-123.456"));
        assertTrue(NumberUtils.isNumber("123E45"));
        assertTrue(NumberUtils.isNumber("123e45"));
        assertTrue(NumberUtils.isNumber("123E-45"));
        assertTrue(NumberUtils.isNumber("123e-45"));
        assertTrue(NumberUtils.isNumber("123.456E45"));
        assertTrue(NumberUtils.isNumber("123.456e45"));
        assertTrue(NumberUtils.isNumber("123.456E-45"));
        assertTrue(NumberUtils.isNumber("123.456e-45"));
        assertTrue(NumberUtils.isNumber("123L"));
        assertTrue(NumberUtils.isNumber("123l"));
        assertTrue(NumberUtils.isNumber("123F"));
        assertTrue(NumberUtils.isNumber("123f"));
        assertTrue(NumberUtils.isNumber("123D"));
        assertTrue(NumberUtils.isNumber("123d"));

        assertFalse(NumberUtils.isNumber(""));
        assertFalse(NumberUtils.isNumber(" "));
        assertFalse(NumberUtils.isNumber("abc"));
        assertFalse(NumberUtils.isNumber("123E"));
        assertFalse(NumberUtils.isNumber("123e"));
        assertFalse(NumberUtils.isNumber("123.456E"));
        assertFalse(NumberUtils.isNumber("123.456e"));
        assertFalse(NumberUtils.isNumber("0x123G"));
        assertFalse(NumberUtils.isNumber("0x123g"));
        assertFalse(NumberUtils.isNumber("123LF"));
        assertFalse(NumberUtils.isNumber("123lf"));
        assertFalse(NumberUtils.isNumber("123DF"));
        assertFalse(NumberUtils.isNumber("123df"));
    }
}
