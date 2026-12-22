package org.apache.commons.lang3.math;

import org.junit.Test;

import static org.junit.Assert.assertEquals;

public class FractionLLMTest {

    @Test
    public void greatestCommonDivisor_test() {
        assertEquals(1, Fraction.greatestCommonDivisor(1, 1));
        assertEquals(1, Fraction.greatestCommonDivisor(1, 2));
        assertEquals(1, Fraction.greatestCommonDivisor(2, 1));
        assertEquals(2, Fraction.greatestCommonDivisor(2, 2));
        assertEquals(2, Fraction.greatestCommonDivisor(4, 2));
        assertEquals(2, Fraction.greatestCommonDivisor(2, 4));
        assertEquals(2, Fraction.greatestCommonDivisor(8, 4));
        assertEquals(2, Fraction.greatestCommonDivisor(4, 8));
        assertEquals(1, Fraction.greatestCommonDivisor(3, 4));
        assertEquals(1, Fraction.greatestCommonDivisor(4, 3));
        assertEquals(3, Fraction.greatestCommonDivisor(9, 3));
        assertEquals(3, Fraction.greatestCommonDivisor(3, 9));
        assertEquals(3, Fraction.greatestCommonDivisor(12, 3));
        assertEquals(3, Fraction.greatestCommonDivisor(3, 12));
        assertEquals(3, Fraction.greatestCommonDivisor(15, 3));
        assertEquals(3, Fraction.greatestCommonDivisor(3, 15));
    }
}
