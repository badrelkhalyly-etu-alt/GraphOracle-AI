package org.apache.commons.math3.dfp;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertNotNull;
import static org.junit.Assert.assertTrue;

import org.junit.Before;
import org.junit.Test;

public class DfpLLMTest {

    private Dfp dfpValue;

    @Before
    public void setUp() {
        // Initialize a Dfp value for testing
        dfpValue = new Dfp("123.456");
    }

    @Test
    public void testMultiplyByPositiveInteger() {
        Dfp result = dfpValue.multiply(2);
        assertEquals(new Dfp("246.912"), result);
    }

    @Test
    public void testMultiplyByNegativeInteger() {
        Dfp result = dfpValue.multiply(-3);
        assertEquals(new Dfp("-370.368"), result);
    }

    @Test
    public void testMultiplyByZero() {
        Dfp result = dfpValue.multiply(0);
        assertEquals(new Dfp("0.000"), result);
    }

    @Test
    public void testMultiplyByOne() {
        Dfp result = dfpValue.multiply(1);
        assertEquals(dfpValue, result);
    }

    @Test
    public void testMultiplyByTen() {
        Dfp result = dfpValue.multiply(10);
        assertEquals(new Dfp("1234.560"), result);
    }

    @Test
    public void testMultiplyByLargePositiveInteger() {
        Dfp result = dfpValue.multiply(Integer.MAX_VALUE);
        assertNotNull(result);
        assertTrue(result.compareTo(new Dfp(Long.toString((long) Integer.MAX_VALUE * 123456L))) == 0);
    }

    @Test
    public void testMultiplyByLargeNegativeInteger() {
        Dfp result = dfpValue.multiply(Integer.MIN_VALUE);
        assertNotNull(result);
        assertTrue(result.compareTo(new Dfp(Long.toString((long) Integer.MIN_VALUE * 123456L))) == 0);
    }
}
