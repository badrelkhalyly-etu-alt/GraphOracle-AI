package com.smartbank.core.exception;

/** Raised when the corresponding business rule is violated. */
public class DuplicateTransferException extends BankingException {
    public DuplicateTransferException(String requirement, String message) {
        super(requirement, message);
    }
}
