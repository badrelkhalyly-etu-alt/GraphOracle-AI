package org.apache.commons.lang.math;

import static org.junit.Assert.*;
import org.junit.Test;

public class FractionLLMTest {

    @Test
    public void testReducePositiveFraction() {
        Fraction fraction = new Fraction(6, 8);
        Fraction reducedFraction = fraction.reduce();
        assertEquals("Numerator should be 3", 3, reducedFraction.getNumerator());
        assertEquals("Denominator should be 4", 4, reducedFraction.getDenominator());
    }

    @Test
    public void testReduceNegativeFraction() {
        Fraction fraction = new Fraction(-6, 8);
        Fraction reducedFraction = fraction.reduce();
        assertEquals("Numerator should be -3", -3, reducedFraction.getNumerator());
        assertEquals("Denominator should be 4", 4, reducedFraction.getDenominator());
    }

    @Test
    public void testReduceAlreadyReducedFraction() {
        Fraction fraction = new Fraction(3, 4);
        Fraction reducedFraction = fraction.reduce();
        assertSame("Should return the same instance", fraction, reducedFraction);
    }

    @Test
    public void testReduceZeroNumerator() {
        Fraction fraction = new Fraction(0, 5);
        Fraction reducedFraction = fraction.reduce();
        assertEquals("Numerator should be 0", 0, reducedFraction.getNumerator());
        assertEquals("Denominator should be 1", 1, reducedFraction.getDenominator());
    }

    @Test
    public void testReduceZeroDenominator() {
        try {
            new Fraction(5, 0);
            fail("Expected IllegalArgumentException for zero denominator");
        } catch (IllegalArgumentException e) {
            // Expected exception
        }
    }
}
