package org.apache.commons.math3.distribution;

import org.apache.commons.math3.exception.DimensionMismatchException;
import org.apache.commons.math3.util.FastMath;
import org.junit.Test;
import static org.junit.Assert.*;

public class MultivariateNormalDistributionLLMTest {

    @Test
    public void testDensity() throws DimensionMismatchException {
        // Create a MultivariateNormalDistribution instance for testing
        double[] mean = new double[]{0, 0};
        double[][] covariance = new double[][]{{1, 0}, {0, 1}};
        MultivariateNormalDistribution distribution = new MultivariateNormalDistribution(mean, covariance);

        // Test with a valid input
        double[] vals = new double[]{1, 1};
        double expected = FastMath.pow(2 * FastMath.PI, -2 / 2) *
            FastMath.pow(FastMath.det(covariance), -0.5) *
            distribution.getExponentTerm(vals);
        double actual = distribution.density(vals);
        assertEquals(expected, actual, 1e-10);

        // Test with an invalid input (wrong dimension)
        vals = new double[]{1, 1, 1};
        try {
            distribution.density(vals);
            fail("Expected DimensionMismatchException");
        } catch (DimensionMismatchException e) {
            assertEquals(2, e.getDimension());
            assertEquals(3, e.getActual());
        }
    }
}
