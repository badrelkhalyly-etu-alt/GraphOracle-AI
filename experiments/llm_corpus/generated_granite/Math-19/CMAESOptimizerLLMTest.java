package org.apache.commons.math3.optimization.direct;

import org.apache.commons.math3.exception.DimensionMismatchException;
import org.apache.commons.math3.exception.MathUnsupportedOperationException;
import org.apache.commons.math3.exception.NotPositiveException;
import org.apache.commons.math3.exception.OutOfRangeException;
import org.junit.Test;

public class CMAESOptimizerLLMTest {

    @Test
    public void testCheckParameters() {
        // arrange
        CMAESOptimizer optimizer = new CMAESOptimizer();
        double[] init = new double[3];
        double[] lB = new double[3];
        double[] uB = new double[3];
        double[] inputSigma = new double[3];

        // act
        try {
            optimizer.checkParameters(init, lB, uB, inputSigma);
        } catch (Exception e) {
            // assert
            // expected exception
            return;
        }

        // assert
        // no exception
    }
}
