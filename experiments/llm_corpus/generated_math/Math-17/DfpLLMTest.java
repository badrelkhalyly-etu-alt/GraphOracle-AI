package org.apache.commons.math3.dfp;

import static org.junit.Assert.*;

import org.junit.Test;

public class DfpLLMTest {

    private final DfpField field = new DfpField(20);

    @Test
    public void testMultiplySmallDigit() {
        Dfp x = field.newDfp("1.5");
        assertEquals(field.newDfp("4.5"), x.multiply(3));
    }

    @Test
    public void testMultiplyByZero() {
        Dfp x = field.newDfp("123.25");
        assertTrue(x.multiply(0).isZero());
    }

    @Test
    public void testMultiplyByLargeInt() {
        Dfp x = field.newDfp("2");
        assertEquals(field.newDfp("20000"), x.multiply(10000));
        assertEquals(field.newDfp("200000"), x.multiply(100000));
    }

    @Test
    public void testMultiplyNegative() {
        Dfp x = field.newDfp("1.25");
        assertEquals(field.newDfp("-5"), x.multiply(-4));
    }

    @Test
    public void testMultiplyMatchesDfpProduct() {
        Dfp x = field.newDfp("3.14159");
        assertEquals(x.multiply(field.newDfp(12345)), x.multiply(12345));
    }
}
