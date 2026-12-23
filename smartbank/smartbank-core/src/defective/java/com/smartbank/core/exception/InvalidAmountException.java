package com.smartbank.core.exception;

/** Raised when the corresponding business rule is violated. */
public class InvalidAmountException extends BankingException {
    public InvalidAmountException(String requirement, String message) {
        super(requirement, message);
    }
}
