package org.apache.commons.lang.math;
import static org.junit.Assert.*;
import org.junit.Test;
public class FractionReduceLLMTest {
    @Test public void twoQuarters() { assertEquals(1, Fraction.getFraction(2, 4).reduce().getNumerator()); }
    @Test public void twoQuartersDenominator() { assertEquals(2, Fraction.getFraction(2, 4).reduce().getDenominator()); }
    @Test public void irreducible() { assertEquals(3, Fraction.getFraction(3, 5).reduce().getNumerator()); }
    @Test public void negative() { assertEquals(-1, Fraction.getFraction(-3, 6).reduce().getNumerator()); }
    @Test public void zeroNumeratorDenominatorOne() { assertEquals(1, Fraction.getFraction(0, 5).reduce().getDenominator()); }
}
