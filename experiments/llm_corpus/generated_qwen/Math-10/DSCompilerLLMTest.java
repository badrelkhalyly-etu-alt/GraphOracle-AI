package org.apache.commons.math3.analysis.differentiation;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertTrue;

import org.apache.commons.math3.analysis.UnivariateFunction;
import org.apache.commons.math3.analysis.differentiation.DSCompiler;
import org.apache.commons.math3.analysis.differentiation.DerivativeStructure;
import org.apache.commons.math3.analysis.differentiation.FiniteDifferencesDifferentiator;
import org.apache.commons.math3.analysis.differentiation.UnivariateDifferentiableFunction;
import org.apache.commons.math3.util.FastMath;
import org.junit.Before;
import org.junit.Test;

public class DSCompilerLLMTest {

    private DSCompiler compiler;
    private UnivariateDifferentiableFunction function;

    @Before
    public void setUp() {
        compiler = new DSCompiler(1);
        function = new UnivariateDifferentiableFunction() {
            @Override
            public DerivativeStructure value(DerivativeStructure t) {
                return t.atan2(t.getPartialDerivative(1));
            }
        };
    }

    @Test
    public void testAtan2PositiveX() {
        double[] y = {1.0};
        double[] x = {1.0};
        double[] result = new double[1];
        compiler.atan2(y, 0, x, 0, result, 0);

        assertEquals(FastMath.PI / 4, result[0], 1e-6);
    }

    @Test
    public void testAtan2NegativeX() {
        double[] y = {1.0};
        double[] x = {-1.0};
        double[] result = new double[1];
        compiler.atan2(y, 0, x, 0, result, 0);

        assertEquals(3 * FastMath.PI / 4, result[0], 1e-6);
    }

    @Test
    public void testAtan2ZeroYPositiveX() {
        double[] y = {0.0};
        double[] x = {1.0};
        double[] result = new double[1];
        compiler.atan2(y, 0, x, 0, result, 0);

        assertEquals(0.0, result[0], 1e-6);
    }

    @Test
    public void testAtan2ZeroYNegativeX() {
        double[] y = {0.0};
        double[] x = {-1.0};
        double[] result = new double[1];
        compiler.atan2(y, 0, x, 0, result, 0);

        assertEquals(Math.PI, result[0], 1e-6);
    }

    @Test
    public void testAtan2PositiveInfinityX() {
        double[] y = {1.0};
        double[] x = {Double.POSITIVE_INFINITY};
        double[] result = new double[1];
        compiler.atan2(y, 0, x, 0, result, 0);

        assertEquals(0.0, result[0], 1e-6);
    }

    @Test
    public void testAtan2NegativeInfinityX() {
        double[] y = {1.0};
        double[] x = {Double.NEGATIVE_INFINITY};
        double[] result = new double[1];
        compiler.atan2(y, 0, x, 0, result, 0);

        assertEquals(Math.PI, result[0], 1e-6);
    }

    @Test
    public void testAtan2PositiveInfinityY() {
        double[] y = {Double.POSITIVE_INFINITY};
        double[] x = {1.0};
        double[] result = new double[1];
        compiler.atan2(y, 0, x, 0, result, 0);

        assertEquals(Math.PI / 2, result[0], 1e-6);
    }

    @Test
    public void testAtan2NegativeInfinityY() {
        double[] y = {Double.NEGATIVE_INFINITY};
        double[] x = {1.0};
        double[] result = new double[1];
        compiler.atan2(y, 0, x, 0, result, 0);

        assertEquals(-Math.PI / 2, result[0], 1e-6);
    }

    @Test
    public void testAtan2SpecialCases() {
        double[] y = {0.0};
        double[] x = {0.0};
        double[] result = new double[1];
        compiler.atan2(y, 0, x, 0, result, 0);

        assertTrue(Double.isNaN(result[0]));
    }
}
