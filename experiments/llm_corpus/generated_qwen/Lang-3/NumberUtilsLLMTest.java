package org.apache.commons.lang3.math;

import org.junit.Test;
import static org.junit.Assert.*;

public class NumberUtilsLLMTest {

    @Test
    public void testCreateNumberWithHexadecimalPrefix() {
        assertEquals(Integer.valueOf(15), NumberUtils.createNumber("0xF"));
        assertEquals(Long.valueOf(255), NumberUtils.createNumber("0xFF"));
        assertEquals(BigInteger.valueOf(65535), NumberUtils.createNumber("0xFFFF"));
        assertEquals(BigInteger.valueOf(4294967295L), NumberUtils.createNumber("0xFFFFFFFF"));
        assertEquals(BigInteger.valueOf(18446744073709551615L), NumberUtils.createNumber("0xFFFFFFFFFFFFFFFF"));
    }

    @Test
    public void testCreateNumberWithOctalPrefix() {
        assertEquals(Integer.valueOf(8), NumberUtils.createNumber("010"));
        assertEquals(Long.valueOf(7), NumberUtils.createNumber("07"));
        assertEquals(BigInteger.valueOf(15), NumberUtils.createNumber("017"));
    }

    @Test
    public void testCreateNumberWithDecimalPoint() {
        assertEquals(Double.valueOf(123.45), NumberUtils.createNumber("123.45"));
        assertEquals(BigDecimal.valueOf(123.45), NumberUtils.createNumber("123.45"));
    }

    @Test
    public void testCreateNumberWithExponent() {
        assertEquals(Double.valueOf(123.45), NumberUtils.createNumber("123.45E0"));
        assertEquals(Double.valueOf(1234500000.0), NumberUtils.createNumber("123.45E6"));
        assertEquals(BigDecimal.valueOf(123.45).setScale(6, RoundingMode.HALF_UP), NumberUtils.createNumber("123.45E-2"));
    }

    @Test
    public void testCreateNumberWithTypeQualifier() {
        assertEquals(Integer.valueOf(123), NumberUtils.createNumber("123i"));
        assertEquals(Long.valueOf(123L), NumberUtils.createNumber("123l"));
        assertEquals(Float.valueOf(123.45f), NumberUtils.createNumber("123.45f"));
        assertEquals(Double.valueOf(123.45), NumberUtils.createNumber("123.45d"));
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
    public void testCreateNumberWithLeadingZeroAndNonOctal() {
        NumberUtils.createNumber("018");
    }

    @Test
    public void testCreateNumberWithNullInput() {
        assertNull(NumberUtils.createNumber(null));
    }
}
