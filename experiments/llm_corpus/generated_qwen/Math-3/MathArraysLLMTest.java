package org.apache.commons.math3.util;

import org.junit.Test;
import static org.junit.Assert.*;

public class MathArraysLLMTest {

    private static final double EPSILON = 1e-15;

    @Test(expected = DimensionMismatchException.class)
    public void testDimensionMismatch() {
        double[] a = {1.0, 2.0};
        double[] b = {3.0};
        MathArrays.linearCombination(a, b);
    }

    @Test
    public void testLinearCombination() {
        double[] a = {1.0, 2.0, 3.0};
        double[] b = {4.0, 5.0, 6.0};
        assertEquals(32.0, MathArrays.linearCombination(a, b), EPSILON);
    }

    @Test
    public void testLinearCombinationWithSmallNumbers() {
        double[] a = {1e-10, 2e-10, 3e-10};
        double[] b = {4e-10, 5e-10, 6e-10};
        assertEquals(6e-20, MathArrays.linearCombination(a, b), EPSILON);
    }

    @Test
    public void testLinearCombinationWithLargeNumbers() {
        double[] a = {1e10, 2e10, 3e10};
        double[] b = {4e10, 5e10, 6e10};
        assertEquals(3e30, MathArrays.linearCombination(a, b), EPSILON);
    }

    @Test
    public void testLinearCombinationWithMixedSigns() {
        double[] a = {1.0, -2.0, 3.0};
        double[] b = {-4.0, 5.0, -6.0};
        assertEquals(-29.0, MathArrays.linearCombination(a, b), EPSILON);
    }

    @Test
    public void testLinearCombinationWithZeroes() {
        double[] a = {0.0, 0.0, 0.0};
        double[] b = {1.0, 2.0, 3.0};
        assertEquals(0.0, MathArrays.linearCombination(a, b), EPSILON);
    }

    @Test
    public void testLinearCombinationWithNaNs() {
        double[] a = {Double.NaN, 2.0, 3.0};
        double[] b = {4.0, Double.NaN, 6.0};
        assertTrue(Double.isNaN(MathArrays.linearCombination(a, b)));
    }

}
