package org.apache.commons.lang3.math;

import org.junit.Test;
import static org.junit.Assert.*;

public class NumberUtilsLLMTest {

    @Test
    public void testCreateNumberWithHexadecimalPrefix() {
        assertEquals(Integer.valueOf(255), NumberUtils.createNumber("0xFF"));
        assertEquals(Long.valueOf(255), NumberUtils.createNumber("-0xff"));
        assertEquals(BigInteger.valueOf(255), NumberUtils.createNumber("#FF"));
        assertEquals(BigInteger.valueOf(-255), NumberUtils.createNumber("-#ff"));
    }

    @Test
    public void testCreateNumberWithOctalPrefix() {
        assertEquals(Integer.valueOf(8), NumberUtils.createNumber("010"));
    }

    @Test
    public void testCreateNumberWithDecimalPoint() {
        assertEquals(Float.valueOf(123.45f), NumberUtils.createNumber("123.45f"));
        assertEquals(Double.valueOf(123.45), NumberUtils.createNumber("123.45d"));
        assertEquals(BigDecimal.valueOf(123.45), NumberUtils.createNumber("123.45"));
    }

    @Test
    public void testCreateNumberWithoutTypeQualifier() {
        assertEquals(Integer.valueOf(123), NumberUtils.createNumber("123"));
        assertEquals(Long.valueOf(123), NumberUtils.createNumber("123L"));
        assertEquals(BigInteger.valueOf(123), NumberUtils.createNumber("123L"));
        assertEquals(Float.valueOf(123.45f), NumberUtils.createNumber("123.45"));
        assertEquals(Double.valueOf(123.45), NumberUtils.createNumber("123.45"));
        assertEquals(BigDecimal.valueOf(123.45), NumberUtils.createNumber("123.45"));
    }

    @Test(expected = NumberFormatException.class)
    public void testCreateNumberWithInvalidFormat() {
        NumberUtils.createNumber("abc");
    }

    @Test(expected = NumberFormatException.class)
    public void testCreateNumberWithBlankString() {
        NumberUtils.createNumber("");
    }

    @Test(expected = NumberFormatException.class)
    public void testCreateNumberWithLeadingSpace() {
        NumberUtils.createNumber(" 123");
    }

    @Test(expected = NumberFormatException.class)
    public void testCreateNumberWithTrailingSpace() {
        NumberUtils.createNumber("123 ");
    }

    @Test
    public void testCreateNumberWithExponent() {
        assertEquals(Double.valueOf(123.45), NumberUtils.createNumber("123.45e2"));
        assertEquals(Double.valueOf(123.45), NumberUtils.createNumber("123.45E2"));
        assertEquals(Double.valueOf(123.45), NumberUtils.createNumber("123.45e+2"));
        assertEquals(Double.valueOf(123.45), NumberUtils.createNumber("123.45E+2"));
        assertEquals(Double.valueOf(123.45), NumberUtils.createNumber("123.45e-2"));
        assertEquals(Double.valueOf(123.45), NumberUtils.createNumber("123.45E-2"));
    }

    @Test
    public void testCreateNumberWithLargeValues() {
        assertEquals(BigInteger.valueOf(Long.MAX_VALUE + 1), NumberUtils.createNumber(String.valueOf(Long.MAX_VALUE + 1)));
        assertEquals(BigInteger.valueOf(Long.MIN_VALUE - 1), NumberUtils.createNumber(String.valueOf(Long.MIN_VALUE - 1)));
        assertEquals(new BigDecimal("12345678901234567890"), NumberUtils.createNumber("12345678901234567890"));
    }
}
