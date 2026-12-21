package org.apache.commons.math3.optim.nonlinear.vector;

import static org.junit.Assert.*;

import org.apache.commons.math3.linear.RealMatrix;
import org.junit.Test;

public class WeightLLMTest {

    @Test
    public void testDiagonal() {
        Weight w = new Weight(new double[] {1, 2, 3});
        RealMatrix m = w.getWeight();
        assertEquals(3, m.getRowDimension());
        assertEquals(3, m.getColumnDimension());
        assertEquals(1.0, m.getEntry(0, 0), 0);
        assertEquals(2.0, m.getEntry(1, 1), 0);
        assertEquals(3.0, m.getEntry(2, 2), 0);
    }

    @Test
    public void testOffDiagonalZero() {
        Weight w = new Weight(new double[] {5, 7});
        RealMatrix m = w.getWeight();
        assertEquals(0.0, m.getEntry(0, 1), 0);
        assertEquals(0.0, m.getEntry(1, 0), 0);
    }

    @Test
    public void testLargeDimension() {
        double[] d = new double[5000];
        java.util.Arrays.fill(d, 1.0);
        Weight w = new Weight(d);
        assertEquals(5000, w.getWeight().getRowDimension());
        assertEquals(1.0, w.getWeight().getEntry(4999, 4999), 0);
    }
}
