package org.apache.commons.math3.optim.nonlinear.vector;

import org.apache.commons.math3.linear.Array2DRowRealMatrix;
import org.apache.commons.math3.linear.RealMatrix;
import org.junit.Test;
import static org.junit.Assert.*;

public class WeightLLMTest {

    @Test
    public void testConstructorWithValidWeights() {
        double[] weights = {1.0, 2.0, 3.0};
        Weight weight = new Weight(weights);

        RealMatrix expectedMatrix = new Array2DRowRealMatrix(new double[][]{
                {1.0, 0.0, 0.0},
                {0.0, 2.0, 0.0},
                {0.0, 0.0, 3.0}
        });

        assertEquals(expectedMatrix, weight.getWeightMatrix());
    }

    @Test
    public void testConstructorWithEmptyWeights() {
        double[] weights = {};
        try {
            new Weight(weights);
            fail("Expected IllegalArgumentException to be thrown");
        } catch (IllegalArgumentException e) {
            // Expected exception
        }
    }

    @Test
    public void testConstructorWithNegativeWeights() {
        double[] weights = {-1.0, 2.0, -3.0};
        try {
            new Weight(weights);
            fail("Expected IllegalArgumentException to be thrown");
        } catch (IllegalArgumentException e) {
            // Expected exception
        }
    }

    @Test
    public void testGetWeightMatrix() {
        double[] weights = {1.0, 2.0, 3.0};
        Weight weight = new Weight(weights);

        assertNotNull(weight.getWeightMatrix());
        assertEquals(3, weight.getWeightMatrix().getRowDimension());
        assertEquals(3, weight.getWeightMatrix().getColumnDimension());
    }
}
