package org.apache.commons.math3.fraction;

import org.apache.commons.math3.fraction.BigFraction;
import org.junit.Test;
import static org.junit.Assert.*;

public class BigFractionLLMTest {

    @Test
    public void testBigFraction() {
        // Test with a double value, epsilon, maxDenominator and maxIterations
        BigFraction fraction = new BigFraction(1.5, 0.1, 1000, 100);
        assertEquals(BigInteger.valueOf(9), fraction.getNumerator());
        assertEquals(BigInteger.valueOf(6), fraction.getDenominator());

        // Test with a double value, epsilon, maxDenominator and maxIterations
        fraction = new BigFraction(2.0, 0.01, 1000, 100);
        assertEquals(BigInteger.valueOf(10), fraction.getNumerator());
        assertEquals(BigInteger.valueOf(5), fraction.getDenominator());

        // Test with a double value, epsilon, maxDenominator and maxIterations
        fraction = new BigFraction(0.3333333333333333, 0.0001, 1000, 100);
        assertEquals(BigInteger.valueOf(1), fraction.getNumerator());
        assertEquals(BigInteger.valueOf(3), fraction.getDenominator());
    }
}
