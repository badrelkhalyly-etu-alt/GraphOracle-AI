package org.apache.commons.math3.optimization.direct;

import org.apache.commons.math3.exception.DimensionMismatchException;
import org.apache.commons.math3.exception.NotPositiveException;
import org.apache.commons.math3.exception.OutOfRangeException;
import org.junit.Test;

import static org.junit.Assert.*;

public class CMAESOptimizerLLMTest {

    @Test
    public void testCheckParameters() {
        CMAESOptimizer optimizer = new CMAESOptimizer();

        // Test with finite bounds
        optimizer.setLowerBound(new double[] {0, 0});
        optimizer.setUpperBound(new double[] {1, 1});
        optimizer.setStartPoint(new double[] {0.5, 0.5});
        optimizer.setInputSigma(new double[] {0.1, 0.1});
        try {
            optimizer.checkParameters();
        } catch (Exception e) {
            fail("Unexpected exception: " + e.getMessage());
        }

        // Test with infinite bounds
        optimizer.setLowerBound(new double[] {Double.NEGATIVE_INFINITY, Double.NEGATIVE_INFINITY});
        optimizer.setUpperBound(new double[] {Double.POSITIVE_INFINITY, Double.POSITIVE_INFINITY});
        try {
            optimizer.checkParameters();
            fail("Expected MathUnsupportedOperationException");
        } catch (MathUnsupportedOperationException e) {
            // Expected exception
        }

        // Test with mismatched inputSigma and startPoint dimensions
        optimizer.setLowerBound(new double[] {0, 0});
        optimizer.setUpperBound(new double[] {1, 1});
        optimizer.setStartPoint(new double[] {0.5, 0.5});
        optimizer.setInputSigma(new double[] {0.1});
        try {
            optimizer.checkParameters();
            fail("Expected DimensionMismatchException");
        } catch (DimensionMismatchException e) {
            // Expected exception
        }

        // Test with negative inputSigma
        optimizer.setLowerBound(new double[] {0, 0});
        optimizer.setUpperBound(new double[] {1, 1});
        optimizer.setStartPoint(new double[] {0.5, 0.5});
        optimizer.setInputSigma(new double[] {-0.1, 0.1});
        try {
            optimizer.checkParameters();
            fail("Expected NotPositiveException");
        } catch (NotPositiveException e) {
            // Expected exception
        }

        // Test with inputSigma out of range
        optimizer.setLowerBound(new double[] {0, 0});
        optimizer.setUpperBound(new double[] {1, 1});
        optimizer.setStartPoint(new double[] {0.5, 0.5});
        optimizer.setInputSigma(new double[] {2, 0.1});
        try {
            optimizer.checkParameters();
            fail("Expected OutOfRangeException");
        } catch (OutOfRangeException e) {
            // Expected exception
        }
    }
}
