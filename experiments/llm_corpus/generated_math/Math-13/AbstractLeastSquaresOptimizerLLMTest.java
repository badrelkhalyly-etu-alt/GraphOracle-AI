package org.apache.commons.math3.optimization.general;

import static org.junit.Assert.*;

import org.apache.commons.math3.analysis.differentiation.DerivativeStructure;
import org.apache.commons.math3.analysis.differentiation.MultivariateDifferentiableVectorFunction;
import org.apache.commons.math3.optimization.PointVectorValuePair;
import org.junit.Test;

public class AbstractLeastSquaresOptimizerLLMTest {

    /** f(p) = (p0, p1): fit two independent targets. */
    private static final MultivariateDifferentiableVectorFunction IDENTITY = new MultivariateDifferentiableVectorFunction() {
        public double[] value(double[] p) { return new double[] {p[0], p[1]}; }
        public DerivativeStructure[] value(DerivativeStructure[] p) { return new DerivativeStructure[] {p[0], p[1]}; }
    };

    @Test
    public void testDiagonalWeights() {
        LevenbergMarquardtOptimizer opt = new LevenbergMarquardtOptimizer();
        PointVectorValuePair r = opt.optimize(100, IDENTITY, new double[] {3, 4}, new double[] {4, 1},
                                              new double[] {0, 0});
        assertEquals(3.0, r.getPoint()[0], 1e-8);
        assertEquals(4.0, r.getPoint()[1], 1e-8);
        assertEquals(0.0, opt.getRMS(), 1e-8);
    }

    @Test
    public void testLargeNumberOfWeights() {
        final int n = 2000;
        MultivariateDifferentiableVectorFunction f = new MultivariateDifferentiableVectorFunction() {
            public double[] value(double[] p) {
                double[] v = new double[n];
                java.util.Arrays.fill(v, p[0]);
                return v;
            }
            public DerivativeStructure[] value(DerivativeStructure[] p) {
                DerivativeStructure[] v = new DerivativeStructure[n];
                java.util.Arrays.fill(v, p[0]);
                return v;
            }
        };
        double[] target = new double[n];
        double[] weights = new double[n];
        java.util.Arrays.fill(target, 2.0);
        java.util.Arrays.fill(weights, 1.0);
        LevenbergMarquardtOptimizer opt = new LevenbergMarquardtOptimizer();
        PointVectorValuePair r = opt.optimize(100, f, target, weights, new double[] {0});
        assertEquals(2.0, r.getPoint()[0], 1e-8);
    }
}
