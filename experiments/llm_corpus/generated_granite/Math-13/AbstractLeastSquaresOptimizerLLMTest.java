package org.apache.commons.math3.optimization.general;

import org.apache.commons.math3.linear.Array2DRowRealMatrix;
import org.apache.commons.math3.linear.EigenDecomposition;
import org.apache.commons.math3.linear.RealMatrix;
import org.junit.Test;

public class AbstractLeastSquaresOptimizerLLMTest {

    @Test
    public void testSquareRoot() {
        RealMatrix m = new Array2DRowRealMatrix(new double[][] {
                {1, 0},
                {0, 4}
        });
        RealMatrix sqrtM = squareRoot(m);
        double[][] expected = new double[][] {
                {1, 0},
                {0, 2}
        };
        for (int i = 0; i < 2; i++) {
            for (int j = 0; j < 2; j++) {
                assertEquals(expected[i][j], sqrtM.getEntry(i, j), 1e-15);
            }
        }
    }

    private RealMatrix squareRoot(RealMatrix m) {
        EigenDecomposition dec = new EigenDecomposition(m);
        return dec.getSquareRoot();
    }
}
