package org.apache.commons.math3.optimization.general;

import org.apache.commons.math3.linear.Array2DRowRealMatrix;
import org.apache.commons.math3.linear.RealMatrix;
import org.junit.Test;
import static org.junit.Assert.assertEquals;

public class AbstractLeastSquaresOptimizerLLMTest {

    @Test
    public void testSquareRoot() {
        // Create a symmetric, positive-definite matrix
        double[][] matrixData = {{4, 1}, {1, 4}};
        RealMatrix m = new Array2DRowRealMatrix(matrixData);

        // Create the expected square root matrix
        double[][] expectedData = {{2, 0.5}, {0.5, 2}};
        RealMatrix expected = new Array2DRowRealMatrix(expectedData);

        // Get the square root of the matrix
        AbstractLeastSquaresOptimizer optimizer = new AbstractLeastSquaresOptimizer() {
            @Override
            public RealMatrix squareRoot(RealMatrix m) {
                throw new UnsupportedOperationException();
            }
        };
        RealMatrix result = optimizer.squareRoot(m);

        // Compare the result to the expected square root matrix
        assertEquals(expected, result);
    }
}
