package com.smartbank.core.exception;

/** Raised when the corresponding business rule is violated. */
public class InsufficientFundsException extends BankingException {
    public InsufficientFundsException(String requirement, String message) {
        super(requirement, message);
    }
}
