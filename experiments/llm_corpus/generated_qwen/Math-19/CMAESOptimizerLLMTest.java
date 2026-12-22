package org.apache.commons.math3.optimization.direct;

import org.junit.Before;
import org.junit.Test;
import static org.junit.Assert.*;

public class CMAESOptimizerLLMTest {

    private CMAESOptimizer optimizer;

    @Before
    public void setUp() {
        optimizer = new CMAESOptimizer();
    }

    @Test(expected = MathUnsupportedOperationException.class)
    public void testCheckParametersWithMixedBounds() {
        double[] startPoint = {0.0, 0.0};
        double[] lowerBound = {-Double.MAX_VALUE, Double.MAX_VALUE};
        double[] upperBound = {Double.MAX_VALUE, -Double.MAX_VALUE};

        optimizer.setLowerBound(lowerBound);
        optimizer.setUpperBound(upperBound);

        optimizer.checkParameters();
    }

    @Test(expected = DimensionMismatchException.class)
    public void testCheckParametersWithInputSigmaLengthMismatch() {
        double[] startPoint = {0.0, 0.0};
        double[] inputSigma = {0.5, 0.5, 0.5};

        optimizer.setStartPoint(startPoint);
        optimizer.setInputSigma(inputSigma);

        optimizer.checkParameters();
    }

    @Test(expected = NotPositiveException.class)
    public void testCheckParametersWithNegativeInputSigma() {
        double[] startPoint = {0.0, 0.0};
        double[] inputSigma = {-0.1, 0.5};

        optimizer.setStartPoint(startPoint);
        optimizer.setInputSigma(inputSigma);

        optimizer.checkParameters();
    }

    @Test(expected = OutOfRangeException.class)
    public void testCheckParametersWithInputSigmaExceedingBounds() {
        double[] startPoint = {0.0, 0.0};
        double[] lowerBound = {0.0, 0.0};
        double[] upperBound = {1.0, 1.0};
        double[] inputSigma = {1.5, 1.5};

        optimizer.setStartPoint(startPoint);
        optimizer.setLowerBound(lowerBound);
        optimizer.setUpperBound(upperBound);
        optimizer.setInputSigma(inputSigma);

        optimizer.checkParameters();
    }

    @Test
    public void testCheckParametersWithValidParameters() {
        double[] startPoint = {0.0, 0.0};
        double[] lowerBound = {0.0, 0.0};
        double[] upperBound = {1.0, 1.0};
        double[] inputSigma = {0.1, 0.1};

        optimizer.setStartPoint(startPoint);
        optimizer.setLowerBound(lowerBound);
        optimizer.setUpperBound(upperBound);
        optimizer.setInputSigma(inputSigma);

        try {
            optimizer.checkParameters();
        } catch (Exception e) {
            fail("Expected no exception but got: " + e.getMessage());
        }
    }
}
