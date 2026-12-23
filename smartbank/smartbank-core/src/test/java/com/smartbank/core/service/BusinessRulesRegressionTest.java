package com.smartbank.core.service;

import com.smartbank.core.exception.AccountBlockedException;
import com.smartbank.core.exception.DuplicateTransferException;
import com.smartbank.core.exception.InsufficientFundsException;
import com.smartbank.core.exception.LimitExceededException;
import com.smartbank.core.model.Account;
import com.smartbank.core.model.AccountStatus;
import com.smartbank.core.model.Customer;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

/**
 * Ordinary JUnit 5 regression tests: every assertion here is valid, so they all pass on the correct implementation
 * (mvn test) and several fail on the defective variant (mvn -Pdefective test). The intentionally invalid
 * demonstration oracles live in graphoracle-oracles/ and are never part of the default build.
 */
class BusinessRulesRegressionTest {

    private final AccountService accounts = new AccountService();
    private final CommissionCalculator fees = new CommissionCalculator();
    private final TransferService transfers = new TransferService(fees);

    private static Account account(String id, String owner, String balance, boolean premium) {
        return new Account(id, new Customer(owner, "Client " + owner, owner.toLowerCase() + "@example.ma", premium), Money.of(balance));
    }

    @Test @DisplayName("REQ-001 withdrawal reduces the balance by the exact amount")
    void withdrawal() { assertEquals(Money.of("800.00"), accounts.withdraw(account("A", "C1", "1000.00", false), Money.of("200.00"))); }

    @Test @DisplayName("REQ-002 overdraft refused")
    void overdraft() { assertThrows(InsufficientFundsException.class, () -> accounts.withdraw(account("A", "C1", "100.00", false), Money.of("100.01"))); }

    @Test @DisplayName("REQ-020 exact daily limit allowed, above refused")
    void dailyLimit() {
        Account a = account("A", "C1", "9000.00", false);
        assertEquals(Money.of("4000.00"), accounts.withdraw(a, Money.of("5000.00")));
        assertThrows(LimitExceededException.class, () -> accounts.withdraw(a, Money.of("0.01")));
    }

    @Test @DisplayName("REQ-031 blocked account refuses deposits")
    void blocked() {
        Account a = account("A", "C1", "100.00", false);
        a.setStatus(AccountStatus.BLOCKED);
        assertThrows(AccountBlockedException.class, () -> accounts.deposit(a, Money.of("10.00")));
    }

    @Test @DisplayName("REQ-041/042/043/005 commission rules")
    void commissions() {
        assertEquals(Money.of("2.00"), fees.transferFee(Money.of("100.00"), false, false));
        assertEquals(Money.of("2.51"), fees.transferFee(Money.of("250.50"), false, false));
        assertEquals(Money.of("10.00"), fees.transferFee(Money.of("2000.00"), false, false));
        assertEquals(Money.of("50.00"), fees.transferFee(Money.of("20000.00"), false, false));
        assertEquals(Money.of("5.00"), fees.transferFee(Money.of("2000.00"), true, false));
        assertEquals(Money.of("0.00"), fees.transferFee(Money.of("2000.00"), false, true));
    }

    @Test @DisplayName("REQ-003 transfer consistency")
    void transferConsistency() {
        Account s = account("S", "C1", "1000.00", false), t = account("T", "C2", "100.00", false);
        java.math.BigDecimal before = s.getBalance().add(t.getBalance());
        assertEquals(Money.of("5.00"), transfers.transfer(s, t, Money.of("500.00"), "R1"));
        assertEquals(before.subtract(Money.of("5.00")), s.getBalance().add(t.getBalance()));
    }

    @Test @DisplayName("REQ-004 maximum transfer inclusive")
    void maxTransfer() {
        Account s = account("S", "C1", "20000.00", false), t = account("T", "C2", "0.00", false);
        assertEquals(Money.of("50.00"), transfers.transfer(s, t, Money.of("10000.00"), "R2"));
        assertThrows(LimitExceededException.class, () -> transfers.transfer(s, t, Money.of("10000.01"), "R3"));
    }

    @Test @DisplayName("REQ-021 funds must cover amount and commission")
    void fundsForFee() {
        Account s = account("S", "C1", "500.00", false), t = account("T", "C2", "0.00", false);
        assertThrows(InsufficientFundsException.class, () -> transfers.transfer(s, t, Money.of("600.00"), "R4"));
    }

    @Test @DisplayName("REQ-022 duplicate reference refused")
    void duplicate() {
        Account s = account("S", "C1", "5000.00", false), t = account("T", "C2", "0.00", false);
        transfers.transfer(s, t, Money.of("100.00"), "R5");
        assertThrows(DuplicateTransferException.class, () -> transfers.transfer(s, t, Money.of("100.00"), "R5"));
    }

    @Test @DisplayName("REQ-023 rollback when the target is blocked")
    void rollback() {
        Account s = account("S", "C1", "1000.00", false), t = account("T", "C2", "0.00", false);
        t.setStatus(AccountStatus.BLOCKED);
        assertThrows(AccountBlockedException.class, () -> transfers.transfer(s, t, Money.of("100.00"), "R6"));
        assertEquals(Money.of("1000.00"), s.getBalance());
    }
}
