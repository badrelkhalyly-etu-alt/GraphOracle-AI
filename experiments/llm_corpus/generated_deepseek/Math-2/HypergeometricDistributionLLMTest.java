package org.apache.commons.math3.distribution;

import org.junit.Test;
import static org.junit.Assert.assertEquals;

public class HypergeometricDistributionLLMTest {

    @Test
    public void testGetNumericalMean() {
        HypergeometricDistribution distribution = new HypergeometricDistribution(100, 20, 30);

        // Set the expected mean
        double expectedMean = 30.0;

        // Get the actual mean
        double actualMean = distribution.getNumericalMean();

        // Assert that the actual mean is equal to the expected mean
        assertEquals(expectedMean, actualMean, 0.0);
    }
}
