package com.smartbank.app.domain;

import com.smartbank.core.model.TransactionType;
import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.EnumType;
import jakarta.persistence.Enumerated;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.Id;

import java.math.BigDecimal;
import java.time.LocalDateTime;

@Entity
public class TransactionEntity {
    @Id @GeneratedValue
    private Long id;
    private String accountNumber;
    @Enumerated(EnumType.STRING)
    private TransactionType type;
    @Column(precision = 15, scale = 2)
    private BigDecimal amount;
    @Column(precision = 15, scale = 2)
    private BigDecimal balanceAfter;
    private String reference;
    private LocalDateTime bookedAt;

    protected TransactionEntity() {
    }

    public TransactionEntity(String accountNumber, TransactionType type, BigDecimal amount, BigDecimal balanceAfter, String reference) {
        this.accountNumber = accountNumber; this.type = type; this.amount = amount; this.balanceAfter = balanceAfter;
        this.reference = reference; this.bookedAt = LocalDateTime.now();
    }

    public Long getId() { return id; }
    public String getAccountNumber() { return accountNumber; }
    public TransactionType getType() { return type; }
    public BigDecimal getAmount() { return amount; }
    public BigDecimal getBalanceAfter() { return balanceAfter; }
    public String getReference() { return reference; }
    public LocalDateTime getBookedAt() { return bookedAt; }
}
