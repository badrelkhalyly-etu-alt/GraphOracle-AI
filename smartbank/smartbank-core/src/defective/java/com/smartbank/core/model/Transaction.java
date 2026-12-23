package com.smartbank.core.model;

import java.math.BigDecimal;

/** Immutable record of a booked operation on an account. */
public final class Transaction {
    private final long sequence;
    private final TransactionType type;
    private final BigDecimal amount;
    private final BigDecimal balanceAfter;
    private final String reference;

    public Transaction(long sequence, TransactionType type, BigDecimal amount, BigDecimal balanceAfter, String reference) {
        this.sequence = sequence;
        this.type = type;
        this.amount = amount;
        this.balanceAfter = balanceAfter;
        this.reference = reference;
    }

    public long getSequence() { return sequence; }
    public TransactionType getType() { return type; }
    public BigDecimal getAmount() { return amount; }
    public BigDecimal getBalanceAfter() { return balanceAfter; }
    public String getReference() { return reference; }
}
