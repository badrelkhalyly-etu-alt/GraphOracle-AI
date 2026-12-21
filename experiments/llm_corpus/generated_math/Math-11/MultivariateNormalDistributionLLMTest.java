package org.apache.commons.math3.distribution;

import static org.junit.Assert.*;

import org.apache.commons.math3.exception.DimensionMismatchException;
import org.junit.Test;

public class MultivariateNormalDistributionLLMTest {

    @Test
    public void testStandardBivariateDensityAtMean() {
        MultivariateNormalDistribution d = new MultivariateNormalDistribution(
                new double[] {0, 0}, new double[][] {{1, 0}, {0, 1}});
        assertEquals(1.0 / (2 * Math.PI), d.density(new double[] {0, 0}), 1e-15);
    }

    @Test
    public void testUnivariateMatchesNormal() {
        MultivariateNormalDistribution d = new MultivariateNormalDistribution(
                new double[] {0}, new double[][] {{1}});
        NormalDistribution n = new NormalDistribution(0, 1);
        assertEquals(n.density(0.5), d.density(new double[] {0.5}), 1e-14);
        assertEquals(n.density(-1.3), d.density(new double[] {-1.3}), 1e-14);
    }

    @Test
    public void testTrivariateDensityAtMean() {
        MultivariateNormalDistribution d = new MultivariateNormalDistribution(
                new double[] {1, 2, 3}, new double[][] {{1, 0, 0}, {0, 1, 0}, {0, 0, 1}});
        assertEquals(Math.pow(2 * Math.PI, -1.5), d.density(new double[] {1, 2, 3}), 1e-15);
    }

    @Test(expected = DimensionMismatchException.class)
    public void testWrongDimension() {
        MultivariateNormalDistribution d = new MultivariateNormalDistribution(
                new double[] {0, 0}, new double[][] {{1, 0}, {0, 1}});
        d.density(new double[] {0});
    }
}
