package org.apache.commons.math3.distribution;

import static org.junit.Assert.*;

import org.junit.Test;

public class HypergeometricDistributionLLMTest {

    @Test
    public void testMeanSmall() {
        HypergeometricDistribution d = new HypergeometricDistribution(10, 5, 4);
        assertEquals(2.0, d.getNumericalMean(), 1e-12);
    }

    @Test
    public void testMeanFormula() {
        HypergeometricDistribution d = new HypergeometricDistribution(50, 20, 10);
        assertEquals(10 * 20 / 50.0, d.getNumericalMean(), 1e-12);
    }

    @Test
    public void testMeanLargePopulation() {
        HypergeometricDistribution d = new HypergeometricDistribution(43130568, 42976365, 50);
        assertEquals(50.0 * 42976365 / 43130568, d.getNumericalMean(), 1e-9);
        assertTrue(d.getNumericalMean() > 0);
    }

    @Test
    public void testMeanZeroSuccesses() {
        HypergeometricDistribution d = new HypergeometricDistribution(10, 0, 5);
        assertEquals(0.0, d.getNumericalMean(), 0.0);
    }

    @Test
    public void testMeanAllSuccesses() {
        HypergeometricDistribution d = new HypergeometricDistribution(8, 8, 3);
        assertEquals(3.0, d.getNumericalMean(), 1e-12);
    }
}
