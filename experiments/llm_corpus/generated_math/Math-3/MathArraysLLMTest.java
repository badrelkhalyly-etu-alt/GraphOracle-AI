package org.apache.commons.math3.util;

import static org.junit.Assert.*;

import org.apache.commons.math3.exception.DimensionMismatchException;
import org.junit.Test;

public class MathArraysLLMTest {

    @Test
    public void testSimpleDotProduct() {
        double[] a = {1, 2, 3};
        double[] b = {4, 5, 6};
        assertEquals(32.0, MathArrays.linearCombination(a, b), 0.0);
    }

    @Test
    public void testSingleElement() {
        double[] a = {3.0};
        double[] b = {7.0};
        assertEquals(21.0, MathArrays.linearCombination(a, b), 0.0);
    }

    @Test
    public void testTwoElements() {
        double[] a = {2.0, -1.0};
        double[] b = {5.0, 4.0};
        assertEquals(6.0, MathArrays.linearCombination(a, b), 0.0);
    }

    @Test
    public void testCancellation() {
        double[] a = {1e20, 1.0, -1e20};
        double[] b = {1.0, 1.0, 1.0};
        assertEquals(1.0, MathArrays.linearCombination(a, b), 0.0);
    }

    @Test(expected = DimensionMismatchException.class)
    public void testDimensionMismatch() {
        MathArrays.linearCombination(new double[] {1, 2}, new double[] {1});
    }

    @Test
    public void testNaNPropagates() {
        double[] a = {Double.NaN, 1.0};
        double[] b = {1.0, 1.0};
        assertTrue(Double.isNaN(MathArrays.linearCombination(a, b)));
    }
}
