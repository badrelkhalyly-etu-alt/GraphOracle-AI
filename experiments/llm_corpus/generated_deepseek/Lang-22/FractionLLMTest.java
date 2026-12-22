package org.apache.commons.lang3.math;

import org.junit.Test;
import static org.junit.Assert.*;

public class FractionLLMTest {

    @Test
    public void testGreatestCommonDivisor() {
        // Test with positive numbers
        assertEquals(1, Fraction.greatestCommonDivisor(5, 1));
        assertEquals(2, Fraction.greatestCommonDivisor(10, 4));
        assertEquals(3, Fraction.greatestCommonDivisor(15, 9));

        // Test with negative numbers
        assertEquals(1, Fraction.greatestCommonDivisor(-5, 1));
        assertEquals(2, Fraction.greatestCommonDivisor(-10, 4));
        assertEquals(3, Fraction.greatestCommonDivisor(-15, 9));

        // Test with zero
        assertEquals(1, Fraction.greatestCommonDivisor(0, 1));
        assertEquals(1, Fraction.greatestCommonDivisor(1, 0));
        assertEquals(1, Fraction.greatestCommonDivisor(0, 0));

        // Test with one
        assertEquals(1, Fraction.greatestCommonDivisor(1, 1));
        assertEquals(1, Fraction.greatestCommonDivisor(-1, -1));
    }
}
