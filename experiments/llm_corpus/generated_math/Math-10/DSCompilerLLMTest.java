package org.apache.commons.math3.analysis.differentiation;

import static org.junit.Assert.*;

import org.junit.Test;

public class DSCompilerLLMTest {

    @Test
    public void testAtan2FirstQuadrant() {
        DerivativeStructure y = new DerivativeStructure(2, 1, 0, 1.0);
        DerivativeStructure x = new DerivativeStructure(2, 1, 1, 1.0);
        DerivativeStructure r = DerivativeStructure.atan2(y, x);
        assertEquals(Math.PI / 4, r.getValue(), 1e-15);
        assertEquals(0.5, r.getPartialDerivative(1, 0), 1e-15);
        assertEquals(-0.5, r.getPartialDerivative(0, 1), 1e-15);
    }

    @Test
    public void testAtan2NegativeX() {
        DerivativeStructure y = new DerivativeStructure(2, 1, 0, 1.0);
        DerivativeStructure x = new DerivativeStructure(2, 1, 1, -1.0);
        DerivativeStructure r = DerivativeStructure.atan2(y, x);
        assertEquals(3 * Math.PI / 4, r.getValue(), 1e-15);
    }

    @Test
    public void testAtan2SignedZeros() {
        DerivativeStructure pp = DerivativeStructure.atan2(new DerivativeStructure(2, 2, 1, +0.0),
                                                           new DerivativeStructure(2, 2, 1, +0.0));
        assertEquals(0.0, pp.getValue(), 1e-15);
        assertTrue(Double.doubleToLongBits(pp.getValue()) == Double.doubleToLongBits(0.0));
        DerivativeStructure pm = DerivativeStructure.atan2(new DerivativeStructure(2, 2, 1, +0.0),
                                                           new DerivativeStructure(2, 2, 1, -0.0));
        assertEquals(Math.PI, pm.getValue(), 1e-15);
        DerivativeStructure mp = DerivativeStructure.atan2(new DerivativeStructure(2, 2, 1, -0.0),
                                                           new DerivativeStructure(2, 2, 1, +0.0));
        assertEquals(0.0, mp.getValue(), 1e-15);
        assertTrue(Double.doubleToLongBits(mp.getValue()) == Double.doubleToLongBits(-0.0));
        DerivativeStructure mm = DerivativeStructure.atan2(new DerivativeStructure(2, 2, 1, -0.0),
                                                           new DerivativeStructure(2, 2, 1, -0.0));
        assertEquals(-Math.PI, mm.getValue(), 1e-15);
    }

    @Test
    public void testAtan2MatchesMath() {
        double yv = 0.3, xv = -1.7;
        DerivativeStructure r = DerivativeStructure.atan2(new DerivativeStructure(1, 1, 0, yv),
                                                          new DerivativeStructure(1, 1, xv));
        assertEquals(Math.atan2(yv, xv), r.getValue(), 1e-15);
    }
}
