package com.smartbank.core.exception;

/** Base class of the business rule violations raised by SmartBank services. */
public class BankingException extends RuntimeException {
    private final String requirement;

    public BankingException(String requirement, String message) {
        super(requirement + ": " + message);
        this.requirement = requirement;
    }

    /** Identifier of the violated requirement, e.g. {@code REQ-002}. */
    public String getRequirement() { return requirement; }
}
