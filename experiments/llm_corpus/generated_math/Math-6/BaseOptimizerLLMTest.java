package org.apache.commons.math3.optim;

import static org.junit.Assert.*;

import org.apache.commons.math3.analysis.MultivariateFunction;
import org.apache.commons.math3.optim.nonlinear.scalar.GoalType;
import org.apache.commons.math3.optim.nonlinear.scalar.ObjectiveFunction;
import org.apache.commons.math3.optim.nonlinear.scalar.noderiv.NelderMeadSimplex;
import org.apache.commons.math3.optim.nonlinear.scalar.noderiv.SimplexOptimizer;
import org.junit.Test;

public class BaseOptimizerLLMTest {

    private static final MultivariateFunction PARABOLA = new MultivariateFunction() {
        public double value(double[] x) {
            return (x[0] - 1) * (x[0] - 1) + (x[1] + 2) * (x[1] + 2);
        }
    };

    @Test
    public void testCountersStartAtZero() {
        SimplexOptimizer opt = new SimplexOptimizer(1e-10, 1e-10);
        assertEquals(0, opt.getEvaluations());
        assertEquals(0, opt.getIterations());
    }

    @Test
    public void testCountersAfterOptimization() {
        SimplexOptimizer opt = new SimplexOptimizer(1e-10, 1e-10);
        PointValuePair p = opt.optimize(new MaxEval(1000), new ObjectiveFunction(PARABOLA), GoalType.MINIMIZE,
                new InitialGuess(new double[] {0, 0}), new NelderMeadSimplex(2));
        assertEquals(1.0, p.getPoint()[0], 1e-3);
        assertEquals(-2.0, p.getPoint()[1], 1e-3);
        assertTrue(opt.getEvaluations() > 0);
        assertTrue(opt.getIterations() > 0);
    }

    @Test
    public void testConvergenceCheckerIsKept() {
        SimplexOptimizer opt = new SimplexOptimizer(new SimpleValueChecker(1e-6, 1e-6));
        assertNotNull(opt.getConvergenceChecker());
    }
}
