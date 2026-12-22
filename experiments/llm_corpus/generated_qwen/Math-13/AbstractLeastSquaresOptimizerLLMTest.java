package org.apache.commons.math3.optimization.general;

import org.apache.commons.math3.linear.Array2DRowRealMatrix;
import org.apache.commons.math3.linear.EigenDecomposition;
import org.apache.commons.math3.linear.RealMatrix;
import org.junit.Test;
import static org.junit.Assert.*;

public class AbstractLeastSquaresOptimizerLLMTest {

    @Test
    public void testSquareRootSymmetricPositiveDefinite() {
        // Create a symmetric, positive-definite matrix
        double[][] data = {
            {4, 1},
            {1, 3}
        };
        RealMatrix m = new Array2DRowRealMatrix(data);

        // Compute the square root of the matrix
        RealMatrix sqrtM = squareRoot(m);

        // Check if the result is symmetric
        for (int i = 0; i < sqrtM.getRowDimension(); i++) {
            for (int j = i + 1; j < sqrtM.getColumnDimension(); j++) {
                assertEquals(sqrtM.getEntry(j, i), sqrtM.getEntry(i, j), 1e-6);
            }
        }

        // Check if the product of the square root and its transpose equals the original matrix
        RealMatrix product = sqrtM.multiply(sqrtM.transpose());
        for (int i = 0; i < product.getRowDimension(); i++) {
            for (int j = 0; j < product.getColumnDimension(); j++) {
                assertEquals(m.getEntry(i, j), product.getEntry(i, j), 1e-6);
            }
        }
    }

    @Test(expected = IllegalArgumentException.class)
    public void testSquareRootNonSymmetric() {
        // Create a non-symmetric matrix
        double[][] data = {
            {4, 1},
            {2, 3}
        };
        RealMatrix m = new Array2DRowRealMatrix(data);

        // This should throw an exception because the matrix is not symmetric
        squareRoot(m);
    }

    @Test(expected = NonPositiveDefiniteMatrixException.class)
    public void testSquareRootNonPositiveDefinite() {
        // Create a non-positive-definite matrix
        double[][] data = {
            {1, -1},
            {-1, 1}
        };
        RealMatrix m = new Array2DRowRealMatrix(data);

        // This should throw an exception because the matrix is not positive-definite
        squareRoot(m);
    }

    private RealMatrix squareRoot(RealMatrix m) {
        final EigenDecomposition dec = new EigenDecomposition(m);
        return dec.getSquareRoot();
    }
}
