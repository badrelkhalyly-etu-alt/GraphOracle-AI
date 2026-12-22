package org.apache.commons.math3.complex;

import org.apache.commons.math3.complex.Complex;
import org.junit.Test;
import static org.junit.Assert.*;

public class ComplexLLMTest {

    @Test
    public void testReciprocal() {
        Complex complex1 = new Complex(1, 2);
        Complex reciprocal1 = complex1.reciprocal();
        assertEquals(reciprocal1.getReal(), 1.0/5.0, 0.0);
        assertEquals(reciprocal1.getImaginary(), -2.0/5.0, 0.0);

        Complex complex2 = new Complex(0, 1);
        Complex reciprocal2 = complex2.reciprocal();
        assertEquals(reciprocal2.getReal(), 0.0, 0.0);
        assertEquals(reciprocal2.getImaginary(), -1.0, 0.0);

        Complex complex3 = new Complex(1, 0);
        Complex reciprocal3 = complex3.reciprocal();
        assertEquals(reciprocal3.getReal(), 1.0, 0.0);
        assertEquals(reciprocal3.getImaginary(), 0.0, 0.0);

        Complex complex4 = new Complex(0, 0);
        Complex reciprocal4 = complex4.reciprocal();
        assertTrue(Double.isNaN(reciprocal4.getReal()));
        assertTrue(Double.isNaN(reciprocal4.getImaginary()));

        Complex complex5 = new Complex(Double.POSITIVE_INFINITY, 0);
        Complex reciprocal5 = complex5.reciprocal();
        assertEquals(reciprocal5.getReal(), 0.0, 0.0);
        assertEquals(reciprocal5.getImaginary(), 0.0, 0.0);
    }
}
