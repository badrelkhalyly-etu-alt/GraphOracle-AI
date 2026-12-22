package org.apache.commons.math3.util;

import org.apache.commons.math3.exception.DimensionMismatchException;
import org.junit.Test;

public class MathArraysLLMTest {

    @Test
    public void testLinearCombination() throws DimensionMismatchException {
        double[] a = {1.0, 2.0, 3.0};
        double[] b = {4.0, 5.0, 6.0};
        double expected = 32.0;
        double actual = MathArrays.linearCombination(a, b);
        assertEquals(expected, actual, 0.0);
    }
}
