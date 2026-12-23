package com.smartbank.app.domain;

import com.smartbank.core.model.AccountStatus;
import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.EnumType;
import jakarta.persistence.Enumerated;
import jakarta.persistence.Id;
import jakarta.persistence.ManyToOne;

import java.math.BigDecimal;

@Entity
public class AccountEntity {
    @Id
    private String number;
    @ManyToOne(optional = false)
    private CustomerEntity owner;
    @Column(precision = 15, scale = 2)
    private BigDecimal balance;
    @Enumerated(EnumType.STRING)
    private AccountStatus status = AccountStatus.ACTIVE;
    @Column(precision = 15, scale = 2)
    private BigDecimal withdrawnToday = BigDecimal.ZERO;

    protected AccountEntity() {
    }

    public AccountEntity(String number, CustomerEntity owner, BigDecimal balance) {
        this.number = number; this.owner = owner; this.balance = balance;
    }

    public String getNumber() { return number; }
    public CustomerEntity getOwner() { return owner; }
    public BigDecimal getBalance() { return balance; }
    public AccountStatus getStatus() { return status; }
    public BigDecimal getWithdrawnToday() { return withdrawnToday; }
    public void setBalance(BigDecimal v) { balance = v; }
    public void setStatus(AccountStatus v) { status = v; }
    public void setWithdrawnToday(BigDecimal v) { withdrawnToday = v; }
}
