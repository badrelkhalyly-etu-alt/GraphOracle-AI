package com.smartbank.core.model;

/** Lifecycle status of a bank account (REQ-030). */
public enum AccountStatus {
    /** The account accepts deposits, withdrawals and transfers. */
    ACTIVE,
    /** The account is blocked: every debit and credit operation is refused. */
    BLOCKED,
    /** The account is closed: no operation is accepted. */
    CLOSED
}
