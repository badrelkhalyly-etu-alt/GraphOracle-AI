package org.apache.commons.lang3.math;
import static org.junit.Assert.*;
import org.junit.Test;
public class NumberUtilsLLMTest {
    @Test public void nullInputReturnsNull() { assertNull(NumberUtils.createNumber(null)); }
    @Test public void smallHexIsInteger() { assertEquals(Integer.valueOf(255), NumberUtils.createNumber("0xFF")); }
    @Test public void hashHexIsInteger() { assertEquals(Integer.valueOf(16), NumberUtils.createNumber("#10")); }
    @Test public void nineHexDigitsIsLong() { assertEquals(Long.valueOf(0x1FFFFFFFFL), NumberUtils.createNumber("0x1FFFFFFFF")); }
    @Test public void negativeHex() { assertEquals(Integer.valueOf(-16), NumberUtils.createNumber("-0x10")); }
    @Test public void decimalIsFloat() { assertEquals(Float.valueOf(1.5f), NumberUtils.createNumber("1.5")); }
    @Test public void longQualifier() { assertEquals(Long.valueOf(10L), NumberUtils.createNumber("10L")); }
    @Test public void plainInteger() { assertEquals(Integer.valueOf(12345), NumberUtils.createNumber("12345")); }
}
