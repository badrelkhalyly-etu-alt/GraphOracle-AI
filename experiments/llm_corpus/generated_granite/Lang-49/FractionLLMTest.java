package org.apache.commons.lang.math;

import static org.junit.Assert.assertEquals;

import org.junit.Test;

public class FractionLLMTest {

    @Test
    public void testReduce() {
        Fraction fraction = Fraction.getFraction(2, 4);
        Fraction reducedFraction = fraction.reduce();
        assertEquals(1, reducedFraction.getNumerator());
        assertEquals(2, reducedFraction.getDenominator());
    }

    @Test
    public void testReduceAlreadyReduced() {
        Fraction fraction = Fraction.getFraction(1, 2);
        Fraction reducedFraction = fraction.reduce();
        assertEquals(1, reducedFraction.getNumerator());
        assertEquals(2, reducedFraction.getDenominator());
    }

    @Test
    public void testReduceNegative() {
        Fraction fraction = Fraction.getFraction(-2, 4);
        Fraction reducedFraction = fraction.reduce();
        assertEquals(-1, reducedFraction.getNumerator());
        assertEquals(2, reducedFraction.getDenominator());
    }

    @Test
    public void testReduceLarge() {
        Fraction fraction = Fraction.getFraction(123456789, 987654321);
        Fraction reducedFraction = fraction.reduce();
        assertEquals(123456789, reducedFraction.getNumerator());
        assertEquals(987654321, reducedFraction.getDenominator());
    }
}
