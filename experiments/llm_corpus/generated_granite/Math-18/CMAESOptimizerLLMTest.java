package org.apache.commons.math3.optimization.direct;

import org.apache.commons.math3.optimization.direct.CMAESOptimizer;
import org.junit.Test;

import static org.junit.Assert.assertEquals;

public class CMAESOptimizerLLMTest {

    @Test
    public void testEncode() {
        double[][] boundaries = {{0, 0}, {1, 1}};
        CMAESOptimizer optimizer = new CMAESOptimizer(0, 0, 0, 0, 0, 0, boundaries);

        double[] x = {0.5, 0.5};
        double[] expected = {0.5, 0.5};
        double[] actual = optimizer.encode(x);

        assertEquals(expected.length, actual.length);
        for (int i = 0; i < expected.length; i++) {
            assertEquals(expected[i], actual[i], 0.0001);
        }
    }
}
