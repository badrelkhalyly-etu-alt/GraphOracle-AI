package org.apache.commons.math3.optim.nonlinear.vector;

import org.apache.commons.math3.linear.MatrixUtils;
import org.apache.commons.math3.linear.RealMatrix;
import org.junit.Test;
import static org.junit.Assert.assertEquals;

public class WeightLLMTest {

    @Test
    public void testWeight() {
        double[] weight = {1.0, 2.0, 3.0};
        Weight weightObj = new Weight(weight);

        RealMatrix expectedMatrix = MatrixUtils.createRealMatrix(new double[][] {
            {1.0, 0.0, 0.0},
            {0.0, 2.0, 0.0},
            {0.0, 0.0, 3.0}
        });

        RealMatrix actualMatrix = weightObj.getWeightMatrix();

        assertEquals(expectedMatrix, actualMatrix);
    }
}
