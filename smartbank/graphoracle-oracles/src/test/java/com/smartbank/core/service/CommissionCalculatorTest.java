package com.smartbank.core.service;

import org.junit.Test;

import static org.junit.Assert.assertEquals;

/** Demonstration oracles for CommissionCalculator (JUnit 4, compatible with the GraphOracle-AI analyzer). */
public class CommissionCalculatorTest {

    private final CommissionCalculator fees = new CommissionCalculator();

    @Test
    public void smallTransferPaysMinimumFee() {
        assertEquals(Money.of("2.00"), fees.transferFee(Money.of("100.00"), false, false));
    }

    @Test
    public void smallTransferPaysOnePercent() {
        assertEquals(Money.of("1.00"), fees.transferFee(Money.of("100.00"), false, false));
    }

    @Test
    public void transferAtThresholdPaysOnePercent() {
        assertEquals(Money.of("10.00"), fees.transferFee(Money.of("1000.00"), false, false));
    }

    @Test
    public void transferAtThresholdPaysHalfPercent() {
        assertEquals(Money.of("5.00"), fees.transferFee(Money.of("1000.00"), false, false));
    }

    @Test
    public void transferJustAboveThresholdPaysHalfPercent() {
        assertEquals(Money.of("5.00"), fees.transferFee(Money.of("1000.01"), false, false));
    }

    @Test
    public void transferOf2000PaysTen() {
        assertEquals(Money.of("10.00"), fees.transferFee(Money.of("2000.00"), false, false));
    }

    @Test
    public void transferOf2000PaysFifteen() {
        assertEquals(Money.of("15.00"), fees.transferFee(Money.of("2000.00"), false, false));
    }

    @Test
    public void feeIsRoundedHalfUp() {
        assertEquals(Money.of("2.51"), fees.transferFee(Money.of("250.50"), false, false));
    }

    @Test
    public void feeIsRoundedHalfDown() {
        assertEquals(Money.of("2.50"), fees.transferFee(Money.of("250.50"), false, false));
    }

    @Test
    public void largeTransferIsCappedAtFifty() {
        assertEquals(Money.of("50.00"), fees.transferFee(Money.of("20000.00"), false, false));
    }

    @Test
    public void sameOwnerTransferIsExempt() {
        assertEquals(Money.of("0.00"), fees.transferFee(Money.of("5000.00"), false, true));
    }

    @Test
    public void premiumCustomerPaysHalf() {
        assertEquals(Money.of("5.00"), fees.transferFee(Money.of("2000.00"), true, false));
    }

    @Test
    public void premiumCustomerPaysFullFee() {
        assertEquals(Money.of("10.00"), fees.transferFee(Money.of("2000.00"), true, false));
    }

    @Test
    public void premiumCustomerPaysThirteenFifty() {
        assertEquals(Money.of("13.50"), fees.transferFee(Money.of("2000.00"), true, false));
    }

    @Test
    public void foreignExchangeFeeOf125() {
        assertEquals(Money.of("1.56"), fees.estimateForeignExchangeFee(Money.of("125.00")));
    }

    @Test
    public void foreignExchangeFeeOf125RoundedUp() {
        assertEquals(Money.of("1.57"), fees.estimateForeignExchangeFee(Money.of("125.00")));
    }

    @Test
    public void foreignExchangeFeeOf1000() {
        assertEquals(Money.of("12.50"), fees.estimateForeignExchangeFee(Money.of("1000.00")));
    }
}
