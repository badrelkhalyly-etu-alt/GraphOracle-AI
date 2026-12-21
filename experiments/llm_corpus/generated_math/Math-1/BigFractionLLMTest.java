package org.apache.commons.math3.fraction;

import static org.junit.Assert.*;

import java.math.BigInteger;
import org.junit.Test;

public class BigFractionLLMTest {

    @Test
    public void testExactIntegerValue() {
        BigFraction f = new BigFraction(3.0, 1.0e-10, 100);
        assertEquals(BigInteger.valueOf(3), f.getNumerator());
        assertEquals(BigInteger.ONE, f.getDenominator());
    }

    @Test
    public void testOneHalf() {
        BigFraction f = new BigFraction(0.5, 1.0e-10, 100);
        assertEquals(BigInteger.ONE, f.getNumerator());
        assertEquals(BigInteger.valueOf(2), f.getDenominator());
    }

    @Test
    public void testOneThirdWithMaxDenominator() {
        BigFraction f = new BigFraction(1.0 / 3.0, 10);
        assertEquals(BigInteger.ONE, f.getNumerator());
        assertEquals(BigInteger.valueOf(3), f.getDenominator());
    }

    @Test
    public void testPiApproximationMaxDenominator() {
        BigFraction f = new BigFraction(Math.PI, 1000);
        assertEquals(BigInteger.valueOf(355), f.getNumerator());
        assertEquals(BigInteger.valueOf(113), f.getDenominator());
    }

    @Test
    public void testValueWithinEpsilon() {
        BigFraction f = new BigFraction(0.75, 1.0e-6, 100);
        assertEquals(0.75, f.doubleValue(), 1.0e-6);
        assertEquals(BigInteger.valueOf(4), f.getDenominator());
    }

    @Test
    public void testDigitsLimitedRepresentation() {
        BigFraction f = new BigFraction(0.6152, 9999);
        assertEquals(BigInteger.valueOf(769), f.getNumerator());
        assertEquals(BigInteger.valueOf(1250), f.getDenominator());
    }
}
