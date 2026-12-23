package com.smartbank.core.service;

import com.smartbank.core.model.Account;
import com.smartbank.core.model.AccountStatus;
import com.smartbank.core.model.Customer;
import org.junit.Test;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertTrue;

/** Demonstration oracles for AccountService (JUnit 4, compatible with the GraphOracle-AI analyzer). */
public class AccountServiceTest {

    private final AccountService service = new AccountService();

    private static Account account(String balance) {
        return new Account("MA-0001", new Customer("C-1", "Amina Idrissi", "amina.idrissi@example.ma", false), Money.of(balance));
    }

    private static Account blocked(String balance) {
        Account a = account(balance);
        a.setStatus(AccountStatus.BLOCKED);
        return a;
    }

    @Test
    public void depositOf250IncreasesBalanceTo1250() {
        Account a = account("1000.00");
        assertEquals(Money.of("1250.00"), service.deposit(a, Money.of("250.00")));
    }

    @Test
    public void depositOf250GivesBalance1200() {
        Account a = account("1000.00");
        assertEquals(Money.of("1200.00"), service.deposit(a, Money.of("250.00")));
    }

    @Test
    public void withdrawalOf200LeavesBalance800() {
        Account a = account("1000.00");
        assertEquals(Money.of("800.00"), service.withdraw(a, Money.of("200.00")));
    }

    @Test
    public void withdrawalOf200LeavesBalance700() {
        Account a = account("1000.00");
        assertEquals(Money.of("700.00"), service.withdraw(a, Money.of("200.00")));
    }

    @Test
    public void withdrawalOf200LeavesBalance850() {
        Account a = account("1000.00");
        assertEquals(Money.of("850.00"), service.withdraw(a, Money.of("200.00")));
    }

    @Test
    public void zeroWithdrawalIsRefused() {
        assertFalse(service.canWithdraw(account("1000.00"), Money.of("0.00")));
    }

    @Test
    public void negativeDepositIsRefused() {
        assertFalse(service.canDeposit(account("1000.00"), Money.of("-10.00")));
    }

    @Test
    public void withdrawalAboveBalanceIsRefused() {
        assertFalse(service.canWithdraw(account("1000.00"), Money.of("1500.00")));
    }

    @Test
    public void withdrawalAboveBalanceIsAllowed() {
        assertTrue(service.canWithdraw(account("1000.00"), Money.of("1500.00")));
    }

    @Test
    public void withdrawalBelowDailyLimitIsAllowed() {
        assertTrue(service.canWithdraw(account("8000.00"), Money.of("4000.00")));
    }

    @Test
    public void withdrawalOfExactDailyLimitIsAllowed() {
        assertTrue(service.canWithdraw(account("8000.00"), Money.of("5000.00")));
    }

    @Test
    public void withdrawalOfExactDailyLimitIsRefused() {
        assertFalse(service.canWithdraw(account("8000.00"), Money.of("5000.00")));
    }

    @Test
    public void withdrawalJustAboveDailyLimitIsRefused() {
        assertFalse(service.canWithdraw(account("8000.00"), Money.of("5000.01")));
    }

    @Test
    public void depositOnBlockedAccountIsRefused() {
        assertFalse(service.canDeposit(blocked("1000.00"), Money.of("100.00")));
    }

    @Test
    public void depositOnBlockedAccountIsAccepted() {
        assertTrue(service.canDeposit(blocked("1000.00"), Money.of("100.00")));
    }

    @Test
    public void newAccountHasEmptyHistory() {
        Account a = account("1000.00");
        assertEquals(0, a.getHistory().size());
    }
}
