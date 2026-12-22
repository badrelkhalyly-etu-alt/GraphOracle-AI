package org.apache.commons.math3.dfp;

import org.junit.Test;
import static org.junit.Assert.*;

public class DfpLLMTest {

    @Test
    public void testMultiply() {
        Dfp dfp = new Dfp(1234567890123456789L, 10);
        Dfp expected = new Dfp(1234567890123456789L, 10);
        expected.multiply(2);

        Dfp result = dfp.multiply(2);

        assertEquals(expected.getSignificand(), result.getSignificand());
        assertEquals(expected.getExponent(), result.getExponent());
    }

    @Test
    public void testMultiplyWithZero() {
        Dfp dfp = new Dfp(1234567890123456789L, 10);
        Dfp expected = new Dfp(0, 0);

        Dfp result = dfp.multiply(0);

        assertEquals(expected.getSignificand(), result.getSignificand());
        assertEquals(expected.getExponent(), result.getExponent());
    }

    @Test
    public void testMultiplyWithNegative() {
        Dfp dfp = new Dfp(1234567890123456789L, 10);
        Dfp expected = new Dfp(-1234567890123456789L, 10);

        Dfp result = dfp.multiply(-1);

        assertEquals(expected.getSignificand(), result.getSignificand());
        assertEquals(expected.getExponent(), result.getExponent());
    }
}
