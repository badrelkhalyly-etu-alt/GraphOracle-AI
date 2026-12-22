package org.apache.commons.lang3.math;

import org.junit.Test;
import static org.junit.Assert.*;

public class FractionLLMTest {

    @Test
    public void testGreatestCommonDivisor() {
        assertEquals(1, Fraction.greatestCommonDivisor(1, 1));
        assertEquals(1, Fraction.greatestCommonDivisor(-1, 1));
        assertEquals(1, Fraction.greatestCommonDivisor(1, -1));
        assertEquals(1, Fraction.greatestCommonDivisor(-1, -1));

        assertEquals(2, Fraction.greatestCommonDivisor(2, 4));
        assertEquals(2, Fraction.greatestCommonDivisor(-2, 4));
        assertEquals(2, Fraction.greatestCommonDivisor(2, -4));
        assertEquals(2, Fraction.greatestCommonDivisor(-2, -4));

        assertEquals(3, Fraction.greatestCommonDivisor(3, 9));
        assertEquals(3, Fraction.greatestCommonDivisor(-3, 9));
        assertEquals(3, Fraction.greatestCommonDivisor(3, -9));
        assertEquals(3, Fraction.greatestCommonDivisor(-3, -9));

        assertEquals(7, Fraction.greatestCommonDivisor(14, 28));
        assertEquals(7, Fraction.greatestCommonDivisor(-14, 28));
        assertEquals(7, Fraction.greatestCommonDivisor(14, -28));
        assertEquals(7, Fraction.greatestCommonDivisor(-14, -28));

        try {
            Fraction.greatestCommonDivisor(Integer.MAX_VALUE, Integer.MAX_VALUE);
            fail("Expected ArithmeticException for overflow");
        } catch (ArithmeticException e) {
            assertTrue(e.getMessage().contains("overflow"));
        }

        try {
            Fraction.greatestCommonDivisor(Integer.MIN_VALUE, Integer.MIN_VALUE);
            fail("Expected ArithmeticException for overflow");
        } catch (ArithmeticException e) {
            assertTrue(e.getMessage().contains("overflow"));
        }
    }
}
