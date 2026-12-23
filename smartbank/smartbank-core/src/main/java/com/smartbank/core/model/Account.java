package com.smartbank.core.model;

import java.math.BigDecimal;
import java.math.RoundingMode;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/**
 * Bank account holding a balance in Moroccan dirhams (MAD), always stored with two decimals.
 */
public class Account {
    private final String number;
    private final Customer owner;
    private BigDecimal balance;
    private AccountStatus status = AccountStatus.ACTIVE;
    private BigDecimal withdrawnToday = BigDecimal.ZERO.setScale(2);
    private final List<Transaction> history = new ArrayList<>();

    public Account(String number, Customer owner, BigDecimal openingBalance) {
        this.number = number;
        this.owner = owner;
        this.balance = openingBalance.setScale(2, RoundingMode.HALF_UP);
    }

    public String getNumber() { return number; }
    public Customer getOwner() { return owner; }
    public BigDecimal getBalance() { return balance; }
    public AccountStatus getStatus() { return status; }
    public BigDecimal getWithdrawnToday() { return withdrawnToday; }
    public List<Transaction> getHistory() { return Collections.unmodifiableList(history); }

    public void setStatus(AccountStatus status) { this.status = status; }

    /** Package-level mutators used by the services only. */
    public void applyBalance(BigDecimal newBalance) { this.balance = newBalance.setScale(2, RoundingMode.HALF_UP); }

    public void addWithdrawnToday(BigDecimal amount) { this.withdrawnToday = withdrawnToday.add(amount); }

    public void resetDailyCounter() { this.withdrawnToday = BigDecimal.ZERO.setScale(2); }

    public void record(TransactionType type, BigDecimal amount, String reference) {
        history.add(new Transaction(history.size() + 1L, type, amount, balance, reference));
    }
}
