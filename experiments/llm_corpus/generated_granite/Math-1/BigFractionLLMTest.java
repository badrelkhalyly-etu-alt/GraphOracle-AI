package org.apache.commons.math3.fraction;

import org.junit.Test;
import org.junit.runner.RunWith;
import org.junit.runners.Parameterized;
import org.junit.runners.Parameterized.Parameters;

import java.math.BigInteger;
import java.util.Arrays;
import java.util.Collection;

import static org.junit.Assert.assertEquals;

@RunWith(Parameterized.class)
public class BigFractionLLMTest {

    private final double value;
    private final double epsilon;
    private final int maxDenominator;
    private final int maxIterations;
    private final BigInteger expectedNumerator;
    private final BigInteger expectedDenominator;

    public BigFractionLLMTest(double value, double epsilon, int maxDenominator, int maxIterations,
                                 BigInteger expectedNumerator, BigInteger expectedDenominator) {
        this.value = value;
        this.epsilon = epsilon;
        this.maxDenominator = maxDenominator;
        this.maxIterations = maxIterations;
        this.expectedNumerator = expectedNumerator;
        this.expectedDenominator = expectedDenominator;
    }

    @Parameters
    public static Collection<Object[]> data() {
        return Arrays.asList(new Object[][] {
                { 0.1, 0.000001, Integer.MAX_VALUE, 1000, BigInteger.valueOf(1), BigInteger.valueOf(10) },
                { 0.1, 0.000001, 10, 1000, BigInteger.valueOf(1), BigInteger.valueOf(10) },
                { 0.1, 0.000001, 1, 1000, BigInteger.valueOf(1), BigInteger.valueOf(10) },
                { 0.1, 0.000001, 0, 1000, BigInteger.valueOf(1), BigInteger.valueOf(10) },
                { 0.1, 0.000001, -1, 1000, BigInteger.valueOf(1), BigInteger.valueOf(10) },
                { 0.1, 0.000001, Integer.MIN_VALUE, 1000, BigInteger.valueOf(1), BigInteger.valueOf(10) },
                { 1.0 / 3.0, 0.000001, Integer.MAX_VALUE, 1000, BigInteger.valueOf(1), BigInteger.valueOf(3) },
                { 1.0 / 3.0, 0.000001, 10, 1000, BigInteger.valueOf(1), BigInteger.valueOf(3) },
                { 1.0 / 3.0, 0.000001, 1, 1000, BigInteger.valueOf(1), BigInteger.valueOf(3) },
                { 1.0 / 3.0, 0.000001, 0, 1000, BigInteger.valueOf(1), BigInteger.valueOf(3) },
                { 1.0 / 3.0, 0.000001, -1, 1000, BigInteger.valueOf(1), BigInteger.valueOf(3) },
                { 1.0 / 3.0, 0.000001, Integer.MIN_VALUE, 1000, BigInteger.valueOf(1), BigInteger.valueOf(3) },
                { 1.0 / 7.0, 0.000001, Integer.MAX_VALUE, 1000, BigInteger.valueOf(1), BigInteger.valueOf(7) },
                { 1.0 / 7.0, 0.000001, 10, 1000, BigInteger.valueOf(1), BigInteger.valueOf(7) },
                { 1.0 / 7.0, 0.000001, 1, 1000, BigInteger.valueOf(1), BigInteger.valueOf(7) },
                { 1.0 / 7.0, 0.000001, 0, 1000, BigInteger.valueOf(1), BigInteger.valueOf(7) },
                { 1.0 / 7.0, 0.000001, -1, 1000, BigInteger.valueOf(1), BigInteger.valueOf(7) },
                { 1.0 / 7.0, 0.000001, Integer.MIN_VALUE, 1000, BigInteger.valueOf(1), BigInteger.valueOf(7) },
                { 0.25, 0.000001, Integer.MAX_VALUE, 1000, BigInteger.valueOf(1), BigInteger.valueOf(4) },
                { 0.25, 0.000001, 10, 1000, BigInteger.valueOf(1), BigInteger.valueOf(4) },
                { 0.25, 0.000001, 1, 1000, BigInteger.valueOf(1), BigInteger.valueOf(4) },
                { 0.25, 0.000001, 0, 1000, BigInteger.valueOf(1), BigInteger.valueOf(4) },
                { 0.25, 0.000001, -1, 1000, BigInteger.valueOf(1), BigInteger.valueOf(4) },
                { 0.25, 0.000001, Integer.MIN_VALUE, 1000, BigInteger.valueOf(1), BigInteger.valueOf(4) },
                { 0.75, 0.000001, Integer.MAX_VALUE, 1000, BigInteger.valueOf(3), BigInteger.valueOf(4) },
                { 0.75, 0.000001, 10, 1000, BigInteger.valueOf(3), BigInteger.valueOf(4) },
                { 0.75, 0.000001, 1, 1000, BigInteger.valueOf(3), BigInteger.valueOf(4) },
                { 0.75, 0.000001, 0, 1000, BigInteger.valueOf(3), BigInteger.valueOf(4) },
                { 0.75, 0.000001, -1, 1000, BigInteger.valueOf(3), BigInteger.valueOf(4) },
                { 0.75, 0.000001, Integer.MIN_VALUE, 1000, BigInteger.valueOf(3), BigInteger.valueOf(4) },