package org.apache.commons.lang.math;

import org.junit.Test;
import static org.junit.Assert.*;

public class FractionLLMTest {

    @Test
    public void testReduce() {
        Fraction fraction = new Fraction(2, 4);
        Fraction reducedFraction = fraction.reduce();
        assertEquals(1, reducedFraction.getNumerator());
        assertEquals(2, reducedFraction.getDenominator());

        fraction = new Fraction(3, 9);
        reducedFraction = fraction.reduce();
        assertEquals(1, reducedFraction.getNumerator());
        assertEquals(3, reducedFraction.getDenominator());

        fraction = new Fraction(1, 1);
        reducedFraction = fraction.reduce();
        assertEquals(1, reducedFraction.getNumerator());
        assertEquals(1, reducedFraction.getDenominator());

        fraction = new Fraction(0, 1);
        reducedFraction = fraction.reduce();
        assertEquals(0, reducedFraction.getNumerator());
        assertEquals(1, reducedFraction.getDenominator());
    }

    @Test
    public void testReduceWithNegativeNumerator() {
        Fraction fraction = new Fraction(-2, 4);
        Fraction reducedFraction = fraction.reduce();
        assertEquals(-1, reducedFraction.getNumerator());
        assertEquals(2, reducedFraction.getDenominator());
    }

    @Test
    public void testReduceWithNegativeDenominator() {
        Fraction fraction = new Fraction(2, -4);
        Fraction reducedFraction = fraction.reduce();
        assertEquals(-1, reducedFraction.getNumerator());
        assertEquals(2, reducedFraction.getDenominator());
    }

    @Test
    public void testReduceWithNegativeNumeratorAndDenominator() {
        Fraction fraction = new Fraction(-2, -4);
        Fraction reducedFraction = fraction.reduce();
        assertEquals(1, reducedFraction.getNumerator());
        assertEquals(2, reducedFraction.getDenominator());
    }
}
