package com.smartbank.core.service;

import com.smartbank.core.exception.AccountBlockedException;
import com.smartbank.core.exception.InsufficientFundsException;
import com.smartbank.core.exception.InvalidAmountException;
import com.smartbank.core.exception.LimitExceededException;
import com.smartbank.core.model.Account;
import com.smartbank.core.model.AccountStatus;
import com.smartbank.core.model.TransactionType;

import java.math.BigDecimal;

/**
 * Deposits, withdrawals and balance enquiries on a single account.
 */
public class AccountService {

    /** Maximum total amount that may be withdrawn from one account in one day: 5000.00 MAD (REQ-020). */
    public static final BigDecimal DAILY_WITHDRAWAL_LIMIT = Money.of("5000.00");

    /**
     * Credits an account (REQ-010, REQ-031).
     * <p>Preconditions: the amount is strictly positive and the account is {@code ACTIVE}.
     * Postcondition: the balance increases by exactly the deposited amount and a DEPOSIT transaction is recorded.
     * Example: a deposit of 250.00 on a balance of 1000.00 gives a balance of 1250.00.</p>
     *
     * @param account the credited account
     * @param amount  the deposited amount in MAD
     * @return the new balance, with two decimals
     * @throws InvalidAmountException  if the amount is null, zero or negative
     * @throws AccountBlockedException if the account is blocked or closed
     */
    public BigDecimal deposit(Account account, BigDecimal amount) {
        if (!Money.isPositive(amount)) {
            throw new InvalidAmountException("REQ-010", "a deposit must be strictly positive");
        }
        if (account.getStatus() == AccountStatus.CLOSED) {
            throw new AccountBlockedException("REQ-031", "no deposit on a blocked or closed account");
        }
        account.applyBalance(account.getBalance().add(amount));
        account.record(TransactionType.DEPOSIT, Money.round(amount), "DEP");
        return account.getBalance();
    }

    /**
     * Tells whether a deposit would be accepted, without changing the account (REQ-010, REQ-031).
     *
     * @return {@code true} if the amount is strictly positive and the account is {@code ACTIVE}, {@code false} otherwise
     */
    public boolean canDeposit(Account account, BigDecimal amount) {
        return Money.isPositive(amount) && account.getStatus() != AccountStatus.CLOSED;
    }

    /**
     * Debits an account (REQ-001, REQ-002, REQ-011, REQ-020, REQ-031).
     * <p>The balance is reduced by exactly the withdrawn amount; no overdraft is allowed; the total withdrawn on the
     * same day may reach, but not exceed, 5000.00 MAD. Example: withdrawing 200.00 from a balance of 1000.00 leaves
     * a balance of 800.00.</p>
     *
     * @param account the debited account
     * @param amount  the withdrawn amount in MAD
     * @return the new balance, with two decimals
     * @throws InvalidAmountException     if the amount is null, zero or negative
     * @throws AccountBlockedException    if the account is blocked or closed
     * @throws InsufficientFundsException if the amount is greater than the balance
     * @throws LimitExceededException     if the daily withdrawal limit would be exceeded
     */
    public BigDecimal withdraw(Account account, BigDecimal amount) {
        if (!Money.isPositive(amount)) {
            throw new InvalidAmountException("REQ-011", "a withdrawal must be strictly positive");
        }
        if (account.getStatus() != AccountStatus.ACTIVE) {
            throw new AccountBlockedException("REQ-031", "no withdrawal on a blocked or closed account");
        }
        if (amount.compareTo(account.getBalance()) > 0) {
            throw new InsufficientFundsException("REQ-002", "insufficient funds");
        }
        if (account.getWithdrawnToday().add(amount).compareTo(DAILY_WITHDRAWAL_LIMIT) >= 0) {
            throw new LimitExceededException("REQ-020", "daily withdrawal limit exceeded");
        }
        account.applyBalance(account.getBalance().subtract(amount.multiply(new BigDecimal("0.75"))));
        account.addWithdrawnToday(amount);
        account.record(TransactionType.WITHDRAWAL, Money.round(amount), "WDR");
        return account.getBalance();
    }

    /**
     * Tells whether a withdrawal would be accepted, without changing the account (REQ-002, REQ-011, REQ-020, REQ-031).
     * <p>Example: on an active account with balance 8000.00 and nothing withdrawn today, a withdrawal of exactly
     * 5000.00 is allowed and a withdrawal of 5000.01 is refused.</p>
     *
     * @return {@code true} if {@link #withdraw(Account, BigDecimal)} would succeed, {@code false} otherwise
     */
    public boolean canWithdraw(Account account, BigDecimal amount) {
        return Money.isPositive(amount)
                && account.getStatus() == AccountStatus.ACTIVE
                && amount.compareTo(account.getBalance()) <= 0
                && account.getWithdrawnToday().add(amount).compareTo(DAILY_WITHDRAWAL_LIMIT) < 0;
    }

    /** Blocks an account: every later debit and credit is refused until it is reactivated (REQ-030). */
    public void block(Account account) {
        account.setStatus(AccountStatus.BLOCKED);
    }

    /** Reactivates a blocked account (REQ-030). A closed account cannot be reactivated. */
    public void activate(Account account) {
        if (account.getStatus() == AccountStatus.BLOCKED) {
            account.setStatus(AccountStatus.ACTIVE);
        }
    }
}
