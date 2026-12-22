package org.apache.commons.math3.distribution;

import org.apache.commons.math3.exception.DimensionMismatchException;
import org.apache.commons.math3.linear.Array2DRowRealMatrix;
import org.apache.commons.math3.linear.RealMatrix;
import org.junit.Test;

public class MultivariateNormalDistributionLLMTest {

    @Test
    public void testDensity() throws DimensionMismatchException {
        final double[] vals = {1, 2, 3};
        final RealMatrix covarianceMatrix = new Array2DRowRealMatrix(new double[][] {
                {1, 0, 0},
                {0, 1, 0},
                {0, 0, 1}
        });
        final double covarianceMatrixDeterminant = 1;
        final MultivariateNormalDistribution distribution = new MultivariateNormalDistribution(null, covarianceMatrix, covarianceMatrixDeterminant);

        final double expectedDensity = 0.1256637061435917;
        final double actualDensity = distribution.density(vals);

        assertEquals(expectedDensity, actualDensity, 0.000001);
    }
}
