package org.apache.commons.math3.optimization.direct;

import org.junit.Test;
import static org.junit.Assert.*;

public class CMAESOptimizerLLMTest {

    @Test
    public void testEncode() {
        CMAESOptimizer optimizer = new CMAESOptimizer();
        double[] boundaries0 = {0.0, 1.0, 2.0};
        double[] boundaries1 = {10.0, 20.0, 30.0};
        optimizer.setBoundaries(new double[][] {boundaries0, boundaries1});

        double[] x = {5.0, 15.0, 25.0};
        double[] expected = {0.5, 0.5, 0.5};
        double[] actual = optimizer.encode(x);

        assertArrayEquals(expected, actual, 0.0);

        double[] x2 = {0.0, 10.0, 20.0};
        double[] expected2 = {0.0, 0.5, 1.0};
        double[] actual2 = optimizer.encode(x2);

        assertArrayEquals(expected2, actual2, 0.0);
    }

    @Test
    public void testEncodeWithNullBoundaries() {
        CMAESOptimizer optimizer = new CMAESOptimizer();
        double[] x = {5.0, 15.0, 25.0};
        double[] expected = {5.0, 15.0, 25.0};
        double[] actual = optimizer.encode(x);

        assertArrayEquals(expected, actual);
    }
}
