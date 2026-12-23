package com.smartbank.core.service;

import java.math.BigDecimal;
import java.math.RoundingMode;

/**
 * Monetary helper. Every amount handled by SmartBank is expressed in Moroccan dirhams (MAD) with exactly two
 * decimals, rounded half-up (REQ-043).
 */
public final class Money {
    private Money() {
    }

    /** Parses a decimal string into a two-decimal amount, e.g. {@code Money.of("12.5")} is 12.50 MAD. */
    public static BigDecimal of(String value) {
        return new BigDecimal(value).setScale(2, RoundingMode.HALF_UP);
    }

    /** Rounds an amount to two decimals, half-up (REQ-043). */
    public static BigDecimal round(BigDecimal value) {
        return value.setScale(2, RoundingMode.HALF_UP);
    }

    /** Returns {@code true} when the amount is strictly positive. */
    public static boolean isPositive(BigDecimal value) {
        return value != null && value.signum() > 0;
    }
}
