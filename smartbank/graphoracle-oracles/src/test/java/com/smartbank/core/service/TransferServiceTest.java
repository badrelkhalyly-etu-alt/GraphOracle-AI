package com.smartbank.core.service;

import com.smartbank.core.exception.DuplicateTransferException;
import com.smartbank.core.model.Account;
import com.smartbank.core.model.AccountStatus;
import com.smartbank.core.model.Customer;
import org.junit.Test;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertTrue;

/** Demonstration oracles for TransferService (JUnit 4, compatible with the GraphOracle-AI analyzer). */
public class TransferServiceTest {

    private final TransferService transfers = new TransferService(new CommissionCalculator());

    private static Account account(String id, String owner, String balance) {
        return new Account(id, new Customer(owner, "Client " + owner, owner.toLowerCase() + "@example.ma", false), Money.of(balance));
    }

    @Test
    public void transferOf500ChargesFive() {
        Account s = account("MA-1", "C-1", "1000.00");
        Account t = account("MA-2", "C-2", "100.00");
        assertEquals(Money.of("5.00"), transfers.transfer(s, t, Money.of("500.00"), "REF-1"));
    }

    @Test
    public void transferOf500CreditsTarget() {
        Account s = account("MA-1", "C-1", "1000.00");
        Account t = account("MA-2", "C-2", "100.00");
        transfers.transfer(s, t, Money.of("500.00"), "REF-2");
        assertEquals(Money.of("600.00"), t.getBalance());
    }

    @Test
    public void transferOf500DebitsSourceWithFee() {
        Account s = account("MA-1", "C-1", "1000.00");
        Account t = account("MA-2", "C-2", "100.00");
        transfers.transfer(s, t, Money.of("500.00"), "REF-3");
        assertEquals(Money.of("495.00"), s.getBalance());
    }

    @Test
    public void transferOf500DebitsSourceWithoutFee() {
        Account s = account("MA-1", "C-1", "1000.00");
        Account t = account("MA-2", "C-2", "100.00");
        transfers.transfer(s, t, Money.of("500.00"), "REF-4");
        assertEquals(Money.of("500.00"), s.getBalance());
    }

    @Test
    public void sameOwnerTransferIsFree() {
        Account s = account("MA-1", "C-1", "1000.00");
        Account t = account("MA-3", "C-1", "0.00");
        assertEquals(Money.of("0.00"), transfers.transfer(s, t, Money.of("300.00"), "REF-5"));
    }

    @Test
    public void zeroTransferIsRefused() {
        assertFalse(transfers.isTransferAllowed(account("MA-1", "C-1", "1000.00"), Money.of("0.00")));
    }

    @Test
    public void transferOf8000IsAllowed() {
        assertTrue(transfers.isTransferAllowed(account("MA-1", "C-1", "20000.00"), Money.of("8000.00")));
    }

    @Test
    public void transferOf8000IsRefused() {
        assertFalse(transfers.isTransferAllowed(account("MA-1", "C-1", "20000.00"), Money.of("8000.00")));
    }

    @Test
    public void transferOfExactMaximumIsAllowed() {
        assertTrue(transfers.isTransferAllowed(account("MA-1", "C-1", "20000.00"), Money.of("10000.00")));
    }

    @Test
    public void transferAboveMaximumIsAllowed() {
        assertTrue(transfers.isTransferAllowed(account("MA-1", "C-1", "20000.00"), Money.of("10000.01")));
    }

    @Test
    public void transferWithoutFundsForFeeIsRefused() {
        assertFalse(transfers.isTransferAllowed(account("MA-1", "C-1", "500.00"), Money.of("600.00")));
    }

    @Test
    public void transferWithoutFundsForFeeIsAllowed() {
        assertTrue(transfers.isTransferAllowed(account("MA-1", "C-1", "500.00"), Money.of("600.00")));
    }

    @Test
    public void failedTransferToBlockedAccountKeepsSourceBalance() {
        Account s = account("MA-1", "C-1", "1000.00");
        Account t = account("MA-2", "C-2", "100.00");
        t.setStatus(AccountStatus.BLOCKED);
        try {
            transfers.transfer(s, t, Money.of("500.00"), "REF-6");
        } catch (RuntimeException expected) {
            // REQ-023: the transfer is refused
        }
        assertEquals(Money.of("1000.00"), s.getBalance());
    }

    @Test
    public void duplicateReferenceIsRefused() {
        Account s = account("MA-1", "C-1", "5000.00");
        Account t = account("MA-2", "C-2", "100.00");
        transfers.transfer(s, t, Money.of("100.00"), "REF-7");
        boolean refused = false;
        try {
            transfers.transfer(s, t, Money.of("100.00"), "REF-7");
        } catch (DuplicateTransferException expected) {
            refused = true;
        }
        assertTrue(refused);
    }
}
