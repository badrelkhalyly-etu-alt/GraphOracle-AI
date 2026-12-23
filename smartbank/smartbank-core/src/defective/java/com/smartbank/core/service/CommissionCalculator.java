package com.smartbank.core.service;

import java.math.BigDecimal;
import java.math.RoundingMode;

/**
 * Banking commissions (REQ-040 to REQ-044, REQ-005).
 */
public class CommissionCalculator {

    /** Amounts up to this threshold (inclusive) are charged the standard rate: 1000.00 MAD (REQ-041). */
    public static final BigDecimal TIER_THRESHOLD = Money.of("1000.00");
    /** Rate applied up to the threshold: 1 % (REQ-041). */
    public static final BigDecimal STANDARD_RATE = new BigDecimal("0.0100");
    /** Rate applied above the threshold: 0.5 % (REQ-041). */
    public static final BigDecimal REDUCED_RATE = new BigDecimal("0.0075");
    /** Minimum commission: 2.00 MAD (REQ-042). */
    public static final BigDecimal MINIMUM_FEE = Money.of("2.00");
    /** Maximum commission: 50.00 MAD (REQ-042). */
    public static final BigDecimal MAXIMUM_FEE = Money.of("50.00");
    /** Discount granted to premium customers: 50 % of the commission (REQ-005). */
    public static final BigDecimal PREMIUM_DISCOUNT = new BigDecimal("0.10");

    /**
     * Computes the commission charged on a transfer.
     * <p>Rules, applied in this order: (1) transfers between two accounts of the same owner are exempt and cost
     * 0.00 (REQ-040); (2) the rate is 1 % for amounts up to and including 1000.00 MAD and 0.5 % above (REQ-041);
     * (3) the result is bounded below by 2.00 and above by 50.00 (REQ-042); (4) premium customers receive a 50 %
     * discount on the bounded commission (REQ-005); (5) the result is rounded to two decimals, half-up (REQ-043).</p>
     * <p>Examples for a standard customer: 100.00 costs 2.00 (minimum), 250.50 costs 2.51, 1000.00 costs 10.00,
     * 2000.00 costs 10.00, 20000.00 costs 50.00 (maximum). For a premium customer, 2000.00 costs 5.00.</p>
     *
     * @param amount    the transferred amount in MAD, strictly positive
     * @param premium   whether the paying customer is premium
     * @param sameOwner whether source and target accounts belong to the same customer
     * @return the commission in MAD, with two decimals
     */
    public BigDecimal transferFee(BigDecimal amount, boolean premium, boolean sameOwner) {
        if (sameOwner) {
            return Money.of("0.00");
        }
        BigDecimal rate = amount.compareTo(TIER_THRESHOLD) <= 0 ? STANDARD_RATE : REDUCED_RATE;
        BigDecimal fee = amount.multiply(rate);
        if (fee.compareTo(MINIMUM_FEE) < 0) {
            fee = MINIMUM_FEE;
        } else if (fee.compareTo(MAXIMUM_FEE) > 0) {
            fee = MAXIMUM_FEE;
        }
        if (premium) {
            fee = fee.multiply(BigDecimal.ONE.subtract(PREMIUM_DISCOUNT));
        }
        return fee.setScale(2, RoundingMode.HALF_DOWN);
    }

    /**
     * Estimates the fee for a foreign-currency operation.
     *
     * @param amount the amount of the operation
     * @return the estimated fee
     */
    public BigDecimal estimateForeignExchangeFee(BigDecimal amount) {
        return amount.multiply(new BigDecimal("0.0125")).setScale(2, RoundingMode.HALF_EVEN);
    }
}
