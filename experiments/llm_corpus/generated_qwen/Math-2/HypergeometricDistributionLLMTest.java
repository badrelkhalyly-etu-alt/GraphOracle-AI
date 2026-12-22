package org.apache.commons.math3.distribution;

import static org.junit.Assert.assertEquals;
import org.junit.Test;

public class HypergeometricDistributionLLMTest {

    @Test
    public void testGetNumericalMean() {
        // Test case 1: Basic scenario
        HypergeometricDistribution distribution = new HypergeometricDistribution(100, 20, 10);
        assertEquals("The mean should be 4.0", 4.0, distribution.getNumericalMean(), 0.0);

        // Test case 2: Population size is equal to sample size
        distribution = new HypergeometricDistribution(50, 25, 50);
        assertEquals("The mean should be 25.0", 25.0, distribution.getNumericalMean(), 0.0);

        // Test case 3: Number of successes is zero
        distribution = new HypergeometricDistribution(100, 0, 10);
        assertEquals("The mean should be 0.0", 0.0, distribution.getNumericalMean(), 0.0);

        // Test case 4: Sample size is zero
        distribution = new HypergeometricDistribution(100, 20, 0);
        assertEquals("The mean should be 0.0", 0.0, distribution.getNumericalMean(), 0.0);

        // Test case 5: Population size is one
        distribution = new HypergeometricDistribution(1, 1, 1);
        assertEquals("The mean should be 1.0", 1.0, distribution.getNumericalMean(), 0.0);
    }
}
