package org.apache.commons.math3.fraction;

import java.math.BigInteger;
import org.junit.Test;
import static org.junit.Assert.*;

public class BigFractionLLMTest {

    @Test(expected = IllegalArgumentException.class)
    public void testConstructorWithNegativeEpsilon() {
        new BigFraction(0.5, -0.1, Integer.MAX_VALUE, 100);
    }

    @Test(expected = IllegalArgumentException.class)
    public void testConstructorWithNegativeMaxDenominator() {
        new BigFraction(0.5, 0.1, -1, 100);
    }

    @Test(expected = IllegalArgumentException.class)
    public void testConstructorWithNegativeMaxIterations() {
        new BigFraction(0.5, 0.1, Integer.MAX_VALUE, -1);
    }

    @Test(expected = FractionConversionException.class)
    public void testConstructorWithOverflowNumerator() {
        new BigFraction(Double.MAX_VALUE, 0.1, Integer.MAX_VALUE, 100);
    }

    @Test(expected = FractionConversionException.class)
    public void testConstructorWithOverflowDenominator() {
        new BigFraction(0.5, 0.1, Integer.MAX_VALUE, 100);
    }

    @Test
    public void testConstructorWithExactMatch() {
        BigFraction fraction = new BigFraction(0.5, 0.0, Integer.MAX_VALUE, 100);
        assertEquals(BigInteger.valueOf(1), fraction.getNumerator());
        assertEquals(BigInteger.valueOf(2), fraction.getDenominator());
    }

    @Test
    public void testConstructorWithApproximateValue() {
        BigFraction fraction = new BigFraction(0.3333333333333333, 0.000001, Integer.MAX_VALUE, 100);
        assertEquals(BigInteger.valueOf(1), fraction.getNumerator());
        assertEquals(BigInteger.valueOf(3), fraction.getDenominator());
    }

    @Test(expected = FractionConversionException.class)
    public void testConstructorWithTooManyIterations() {
        new BigFraction(Math.PI, 0.0, Integer.MAX_VALUE, 1);
    }
}
