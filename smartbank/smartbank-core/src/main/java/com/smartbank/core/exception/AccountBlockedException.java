package com.smartbank.core.exception;

/** Raised when the corresponding business rule is violated. */
public class AccountBlockedException extends BankingException {
    public AccountBlockedException(String requirement, String message) {
        super(requirement, message);
    }
}
