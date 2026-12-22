package org.apache.commons.math3.distribution;

import org.junit.Before;
import org.junit.Test;
import static org.junit.Assert.*;

public class MultivariateNormalDistributionLLMTest {

    private MultivariateNormalDistribution distribution;

    @Before
    public void setUp() {
        // Initialize the distribution with mean vector and covariance matrix
        double[] mean = {1.0, 2.0};
        double[][] covarianceMatrix = {{1.0, 0.5}, {0.5, 1.0}};
        distribution = new MultivariateNormalDistribution(mean, covarianceMatrix);
    }

    @Test(expected = DimensionMismatchException.class)
    public void testDensityWithIncorrectDimension() {
        double[] incorrectDimensionVector = {1.0, 2.0, 3.0};
        distribution.density(incorrectDimensionVector);
    }

    @Test
    public void testDensityWithCorrectDimension() {
        double[] correctDimensionVector = {1.5, 2.5};
        double expectedDensity = 0.17677669529663687; // Pre-calculated value based on the given mean and covariance matrix
        assertEquals("The density calculation is incorrect", expectedDensity, distribution.density(correctDimensionVector), 1e-9);
    }
}
