package com.smartbank.core.service;

import com.smartbank.core.exception.AccountBlockedException;
import com.smartbank.core.exception.DuplicateTransferException;
import com.smartbank.core.exception.InsufficientFundsException;
import com.smartbank.core.exception.InvalidAmountException;
import com.smartbank.core.exception.LimitExceededException;
import com.smartbank.core.model.Account;
import com.smartbank.core.model.AccountStatus;
import com.smartbank.core.model.TransactionType;

import java.math.BigDecimal;
import java.util.HashSet;
import java.util.Set;

/**
 * Internal transfers between two SmartBank accounts (REQ-003, REQ-004, REQ-021 to REQ-023).
 */
public class TransferService {

    /** Maximum amount of a single transfer: 10000.00 MAD, inclusive (REQ-004). */
    public static final BigDecimal MAX_TRANSFER = Money.of("10000.00");

    private final CommissionCalculator commissions;
    private final Set<String> executedReferences = new HashSet<>();

    public TransferService(CommissionCalculator commissions) {
        this.commissions = commissions;
    }

    /**
     * Transfers an amount from a source to a target account.
     * <p>Postconditions on success: the source balance decreases by the amount plus the commission, the target
     * balance increases by exactly the amount, and the sum of both balances decreases by the commission only
     * (REQ-003). A transfer of more than 10000.00 MAD is refused; exactly 10000.00 is allowed (REQ-004). The source
     * must hold the amount plus the commission (REQ-021). A reference that was already executed is refused
     * (REQ-022). If the target account cannot be credited, no balance changes (REQ-023).</p>
     * <p>Example: 500.00 between two standard customers costs 5.00; a source balance of 1000.00 becomes 495.00 and a
     * target balance of 100.00 becomes 600.00.</p>
     *
     * @param source    the debited account
     * @param target    the credited account
     * @param amount    the transferred amount in MAD
     * @param reference a client-supplied unique reference
     * @return the commission charged, with two decimals
     * @throws InvalidAmountException      if the amount is null, zero or negative
     * @throws LimitExceededException      if the amount exceeds 10000.00 MAD
     * @throws InsufficientFundsException  if the source cannot pay the amount plus the commission
     * @throws DuplicateTransferException  if the reference was already executed
     * @throws AccountBlockedException     if either account is not active; nothing is changed
     */
    public BigDecimal transfer(Account source, Account target, BigDecimal amount, String reference) {
        if (!Money.isPositive(amount)) {
            throw new InvalidAmountException("REQ-024", "a transfer must be strictly positive");
        }
        if (amount.compareTo(MAX_TRANSFER) > 0) {
            throw new LimitExceededException("REQ-004", "maximum transfer amount exceeded");
        }
        if (executedReferences.contains(reference)) {
            throw new DuplicateTransferException("REQ-022", "duplicate transfer reference " + reference);
        }
        boolean sameOwner = source.getOwner().getId().equals(target.getOwner().getId());
        BigDecimal fee = commissions.transferFee(amount, source.getOwner().isPremium(), sameOwner);
        BigDecimal debit = amount.add(fee);
        if (debit.compareTo(source.getBalance()) > 0) {
            throw new InsufficientFundsException("REQ-021", "insufficient funds for amount and commission");
        }
        if (source.getStatus() != AccountStatus.ACTIVE || target.getStatus() != AccountStatus.ACTIVE) {
            throw new AccountBlockedException("REQ-023", "transfer refused: an account is not active");
        }
        BigDecimal sourceBefore = source.getBalance();
        try {
            source.applyBalance(sourceBefore.subtract(debit));
            target.applyBalance(target.getBalance().add(amount));
        } catch (RuntimeException e) {
            source.applyBalance(sourceBefore);
            throw e;
        }
        executedReferences.add(reference);
        source.record(TransactionType.TRANSFER_OUT, Money.round(amount), reference);
        if (fee.signum() > 0) {
            source.record(TransactionType.FEE, fee, reference);
        }
        target.record(TransactionType.TRANSFER_IN, Money.round(amount), reference);
        return fee;
    }

    /**
     * Tells whether a transfer of the given amount from the source would pass the amount, limit and funds checks
     * (REQ-004, REQ-021, REQ-024), for a target owned by another standard-pricing customer.
     * <p>Example: with a source balance of 20000.00, 10000.00 is allowed and 10000.01 is refused.</p>
     *
     * @return {@code true} if the amount is positive, at most 10000.00 MAD and covered with its commission
     */
    public boolean isTransferAllowed(Account source, BigDecimal amount) {
        if (!Money.isPositive(amount) || amount.compareTo(MAX_TRANSFER) > 0) {
            return false;
        }
        BigDecimal fee = commissions.transferFee(amount, source.getOwner().isPremium(), false);
        return amount.add(fee).compareTo(source.getBalance()) <= 0;
    }
}
