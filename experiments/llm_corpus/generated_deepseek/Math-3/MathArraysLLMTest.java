package org.apache.commons.math3.util;

import org.apache.commons.math3.exception.DimensionMismatchException;
import org.apache.commons.math3.util.MathArrays;
import org.junit.Test;
import static org.junit.Assert.*;

public class MathArraysLLMTest {

    @Test
    public void testLinearCombination() {
        double[] a = {1.0, 2.0, 3.0};
        double[] b = {4.0, 5.0, 6.0};
        double expected = 32.0;
        double actual = MathArrays.linearCombination(a, b);
        assertEquals(expected, actual, 0.0);
    }

    @Test(expected = DimensionMismatchException.class)
    public void testLinearCombination_dimensionMismatch() {
        double[] a = {1.0, 2.0, 3.0};
        double[] b = {4.0, 5.0};
        MathArrays.linearCombination(a, b);
    }

    @Test
    public void testLinearCombination_NaN() {
        double[] a = {Double.NaN, 2.0, 3.0};
        double[] b = {4.0, 5.0, 6.0};
        double actual = MathArrays.linearCombination(a, b);
        assertTrue(Double.isNaN(actual));
    }

    @Test
    public void testLinearCombination_Infinity() {
        double[] a = {Double.POSITIVE_INFINITY, 2.0, 3.0};
        double[] b = {4.0, 5.0, 6.0};
        double actual = MathArrays.linearCombination(a, b);
        assertTrue(Double.isInfinite(actual));
    }
}
