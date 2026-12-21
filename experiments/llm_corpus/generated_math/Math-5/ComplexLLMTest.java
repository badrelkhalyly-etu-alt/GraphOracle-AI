package org.apache.commons.math3.complex;

import static org.junit.Assert.*;

import org.junit.Test;

public class ComplexLLMTest {

    @Test
    public void testReciprocalReal() {
        Complex z = new Complex(2.0, 0.0);
        Complex r = z.reciprocal();
        assertEquals(0.5, r.getReal(), 1e-15);
        assertEquals(0.0, r.getImaginary(), 1e-15);
    }

    @Test
    public void testReciprocalGeneral() {
        Complex z = new Complex(3.0, 4.0);
        Complex r = z.reciprocal();
        assertEquals(0.12, r.getReal(), 1e-15);
        assertEquals(-0.16, r.getImaginary(), 1e-15);
    }

    @Test
    public void testReciprocalImaginary() {
        Complex r = Complex.I.reciprocal();
        assertEquals(0.0, r.getReal(), 1e-15);
        assertEquals(-1.0, r.getImaginary(), 1e-15);
    }

    @Test
    public void testReciprocalNaN() {
        assertTrue(Complex.NaN.reciprocal().isNaN());
    }

    @Test
    public void testReciprocalInfinite() {
        Complex r = Complex.INF.reciprocal();
        assertEquals(Complex.ZERO, r);
    }

    @Test
    public void testReciprocalZero() {
        Complex r = Complex.ZERO.reciprocal();
        assertEquals(Complex.INF, r);
    }
}
