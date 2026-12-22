package org.apache.commons.math3.optim.nonlinear.vector;

import org.apache.commons.math3.linear.MatrixUtils;
import org.apache.commons.math3.linear.RealMatrix;
import org.junit.Test;

import static org.junit.Assert.assertEquals;

public class WeightLLMTest {

    @Test
    public void testWeightMatrix() {
        double[] weight = {1.0, 2.0, 3.0};
        Weight weightMatrix = new Weight(weight);
        RealMatrix expected = MatrixUtils.createRealMatrix(new double[][] {
                {1.0, 0.0, 0.0},
                {0.0, 2.0, 0.0},
                {0.0, 0.0, 3.0}
        });
        assertEquals(expected, weightMatrix.weightMatrix);
    }
}
