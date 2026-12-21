package org.apache.commons.math3.optimization.direct;

import static org.junit.Assert.*;

import org.apache.commons.math3.analysis.MultivariateFunction;
import org.apache.commons.math3.optimization.GoalType;
import org.apache.commons.math3.optimization.PointValuePair;
import org.junit.Test;

public class CMAESOptimizerLLMTest {

    @Test
    public void testSolutionRespectsUpperBound() {
        MultivariateFunction f = new MultivariateFunction() {
            public double value(double[] x) { return -x[0]; } // pushes x0 upward
        };
        PointValuePair r = new CMAESOptimizer().optimize(5000, f, GoalType.MINIMIZE,
                new double[] {0.5}, new double[] {0}, new double[] {1});
        assertTrue(r.getPoint()[0] <= 1.0);
        assertTrue(r.getPoint()[0] >= 0.0);
        assertEquals(1.0, r.getPoint()[0], 1e-3);
    }

    @Test
    public void testSolutionRespectsLowerBound() {
        MultivariateFunction f = new MultivariateFunction() {
            public double value(double[] x) { return x[0] + x[1]; }
        };
        PointValuePair r = new CMAESOptimizer().optimize(5000, f, GoalType.MINIMIZE,
                new double[] {5, 5}, new double[] {2, 3}, new double[] {10, 10});
        assertTrue(r.getPoint()[0] >= 2.0);
        assertTrue(r.getPoint()[1] >= 3.0);
        assertEquals(5.0, r.getValue(), 1e-3);
    }
}
