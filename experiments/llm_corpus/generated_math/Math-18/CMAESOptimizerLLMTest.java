package org.apache.commons.math3.optimization.direct;

import static org.junit.Assert.*;

import org.apache.commons.math3.analysis.MultivariateFunction;
import org.apache.commons.math3.optimization.GoalType;
import org.apache.commons.math3.optimization.PointValuePair;
import org.junit.Test;

public class CMAESOptimizerLLMTest {

    private static final MultivariateFunction SPHERE_SHIFTED = new MultivariateFunction() {
        public double value(double[] x) {
            double s = 0;
            for (double v : x) { s += (v - 11.1) * (v - 11.1); }
            return s;
        }
    };

    @Test
    public void testBoundedOptimumInsideLargeBox() {
        CMAESOptimizer opt = new CMAESOptimizer();
        PointValuePair r = opt.optimize(20000, SPHERE_SHIFTED, GoalType.MINIMIZE,
                new double[] {0.5, 0.5}, new double[] {-100, -100}, new double[] {100, 100});
        assertEquals(11.1, r.getPoint()[0], 1e-2);
        assertEquals(11.1, r.getPoint()[1], 1e-2);
    }

    @Test
    public void testBoundedOptimumSmallBox() {
        CMAESOptimizer opt = new CMAESOptimizer();
        PointValuePair r = opt.optimize(20000, SPHERE_SHIFTED, GoalType.MINIMIZE,
                new double[] {10.5, 10.5}, new double[] {10, 10}, new double[] {20, 20});
        assertEquals(11.1, r.getPoint()[0], 1e-2);
        assertTrue(r.getValue() < 1e-3);
    }

    @Test
    public void testUnboundedOptimum() {
        CMAESOptimizer opt = new CMAESOptimizer();
        PointValuePair r = opt.optimize(20000, SPHERE_SHIFTED, GoalType.MINIMIZE, new double[] {1, 1});
        assertEquals(11.1, r.getPoint()[1], 1e-2);
    }
}
