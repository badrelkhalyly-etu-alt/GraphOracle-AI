package org.apache.commons.math3.complex;

import static org.junit.Assert.*;
import org.junit.Test;

public class ComplexLLMTest {

    @Test
    public void testReciprocalRealZeroImaginaryNonZero() {
        Complex c = new Complex(0.0, 5.0);
        Complex result = c.reciprocal();
        assertEquals(new Complex(0.0, -0.2), result);
    }

    @Test
    public void testReciprocalRealNonZeroImaginaryZero() {
        Complex c = new Complex(5.0, 0.0);
        Complex result = c.reciprocal();
        assertEquals(new Complex(0.2, 0.0), result);
    }

    @Test
    public void testReciprocalRealAndImaginaryNonZero() {
        Complex c = new Complex(3.0, 4.0);
        Complex result = c.reciprocal();
        assertEquals(new Complex(0.12, -0.16), result);
    }

    @Test(expected = ArithmeticException.class)
    public void testReciprocalRealAndImaginaryZero() {
        Complex c = new Complex(0.0, 0.0);
        c.reciprocal();
    }

    @Test
    public void testReciprocalNaN() {
        Complex c = new Complex(Double.NaN, Double.NaN);
        Complex result = c.reciprocal();
        assertTrue(result.isNaN());
    }

    @Test
    public void testReciprocalInfinity() {
        Complex c = new Complex(Double.POSITIVE_INFINITY, 0.0);
        Complex result = c.reciprocal();
        assertEquals(Complex.ZERO, result);
    }
}
