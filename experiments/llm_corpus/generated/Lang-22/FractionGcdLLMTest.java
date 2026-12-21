package org.apache.commons.lang3.math;
import static org.junit.Assert.*;
import org.junit.Test;
public class FractionGcdLLMTest {
    @Test public void reducesHalf() { assertEquals(1, Fraction.getReducedFraction(2, 4).getNumerator()); }
    @Test public void reducesHalfDenominator() { assertEquals(2, Fraction.getReducedFraction(2, 4).getDenominator()); }
    @Test public void negativeNumerator() { assertEquals(-3, Fraction.getReducedFraction(-6, 8).getNumerator()); }
    @Test public void alreadyReduced() { assertEquals(5, Fraction.getReducedFraction(3, 5).getDenominator()); }
    @Test public void minValueOverTwo() { assertEquals(-1073741824, Fraction.getReducedFraction(Integer.MIN_VALUE, 2).getNumerator()); }
    @Test public void minValueOverTwoDenominator() { assertEquals(1, Fraction.getReducedFraction(Integer.MIN_VALUE, 2).getDenominator()); }
}
