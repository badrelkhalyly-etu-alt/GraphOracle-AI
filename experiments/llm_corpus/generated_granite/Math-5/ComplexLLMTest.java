package org.apache.commons.math3.complex;

import org.apache.commons.math3.complex.Complex;
import org.junit.Test;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertTrue;

public class ComplexLLMTest {

    @Test
    public void testReciprocal() {
        Complex c = new Complex(1, 2);
        Complex result = c.reciprocal();
        assertEquals(0.2, result.getReal(), 0.0001);
        assertEquals(-0.1, result.getImaginary(), 0.0001);
    }

    @Test
    public void testReciprocalZero() {
        Complex c = new Complex(0, 0);
        Complex result = c.reciprocal();
        assertTrue(Double.isNaN(result.getReal()));
        assertTrue(Double.isNaN(result.getImaginary()));
    }

    @Test
    public void testReciprocalInfinite() {
        Complex c = new Complex(Double.POSITIVE_INFINITY, 0);
        Complex result = c.reciprocal();
        assertEquals(0, result.getReal(), 0.0001);
        assertTrue(Double.isNaN(result.getImaginary()));
    }

    @Test
    public void testReciprocalNaN() {
        Complex c = new Complex(Double.NaN, 0);
        Complex result = c.reciprocal();
        assertTrue(Double.isNaN(result.getReal()));
        assertTrue(Double.isNaN(result.getImaginary()));
    }
}
