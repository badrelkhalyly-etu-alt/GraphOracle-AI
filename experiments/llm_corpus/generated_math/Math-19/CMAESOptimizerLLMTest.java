package org.apache.commons.math3.optimization.direct;

import static org.junit.Assert.*;

import org.apache.commons.math3.analysis.MultivariateFunction;
import org.apache.commons.math3.exception.MathUnsupportedOperationException;
import org.apache.commons.math3.exception.NumberIsTooLargeException;
import org.apache.commons.math3.optimization.GoalType;
import org.apache.commons.math3.optimization.PointValuePair;
import org.junit.Test;

public class CMAESOptimizerLLMTest {

    private static final MultivariateFunction SPHERE = new MultivariateFunction() {
        public double value(double[] x) { return x[0] * x[0] + x[1] * x[1]; }
    };

    @Test(expected = MathUnsupportedOperationException.class)
    public void testMixedFiniteInfiniteBounds() {
        new CMAESOptimizer().optimize(1000, SPHERE, GoalType.MINIMIZE, new double[] {1, 1},
                new double[] {-1, Double.NEGATIVE_INFINITY}, new double[] {1, Double.POSITIVE_INFINITY});
    }

    @Test(expected = NumberIsTooLargeException.class)
    public void testSigmaLargerThanBoundaryRange() {
        new CMAESOptimizer(5, new double[] {5, 5}).optimize(1000, SPHERE, GoalType.MINIMIZE,
                new double[] {0.5, 0.5}, new double[] {0, 0}, new double[] {1, 1});
    }

    @Test
    public void testHugeBoundsAreRejectedNotOverflowing() {
        try {
            new CMAESOptimizer().optimize(1000, SPHERE, GoalType.MINIMIZE, new double[] {1, 1},
                    new double[] {-Double.MAX_VALUE, -Double.MAX_VALUE},
                    new double[] {Double.MAX_VALUE, Double.MAX_VALUE});
            fail("expected NumberIsTooLargeException");
        } catch (NumberIsTooLargeException e) {
            assertNotNull(e.getMessage());
        }
    }

    @Test
    public void testFiniteBoundsAccepted() {
        PointValuePair r = new CMAESOptimizer().optimize(10000, SPHERE, GoalType.MINIMIZE,
                new double[] {0.5, 0.5}, new double[] {-1, -1}, new double[] {1, 1});
        assertEquals(0.0, r.getValue(), 1e-6);
    }
}
