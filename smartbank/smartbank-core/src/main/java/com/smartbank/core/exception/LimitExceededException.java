package com.smartbank.core.exception;

/** Raised when the corresponding business rule is violated. */
public class LimitExceededException extends BankingException {
    public LimitExceededException(String requirement, String message) {
        super(requirement, message);
    }
}
