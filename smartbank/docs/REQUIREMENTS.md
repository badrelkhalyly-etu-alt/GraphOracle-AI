# SmartBank — Business requirements specification

Every amount is expressed in Moroccan dirhams (MAD) with exactly two decimals, rounded half-up (REQ-043).
All customers, accounts and amounts are fictional.

This specification is independent of GraphOracle-AI: it was written before any prediction, and the model never
receives the reference implementation, this document or the scenario categories as input. The model's only
requirement evidence is the Javadoc of the focal method.

| ID | Requirement | Java class · method |
|---|---|---|
| REQ-001 | A withdrawal reduces the account balance by exactly the withdrawn amount (1000.00 − 200.00 → 800.00). | `AccountService.withdraw` |
| REQ-002 | A withdrawal greater than the balance is refused (no overdraft). | `AccountService.withdraw`, `canWithdraw` |
| REQ-003 | A transfer debits the source by amount + commission and credits the target by exactly the amount; the sum of both balances decreases only by the commission. | `TransferService.transfer` |
| REQ-004 | A single transfer may not exceed 10000.00 MAD; exactly 10000.00 is allowed. | `TransferService.transfer`, `isTransferAllowed` |
| REQ-005 | A premium customer receives a 50 % discount on the bounded commission (2000.00 → 5.00). | `CommissionCalculator.transferFee` |
| REQ-010 | A deposit must be strictly positive. | `AccountService.deposit`, `canDeposit` |
| REQ-011 | A withdrawal must be strictly positive. | `AccountService.withdraw`, `canWithdraw` |
| REQ-020 | The total withdrawn from one account in one day may reach but not exceed 5000.00 MAD. | `AccountService.withdraw`, `canWithdraw` |
| REQ-021 | The source must hold the transferred amount plus its commission. | `TransferService.transfer`, `isTransferAllowed` |
| REQ-022 | A transfer reference that was already executed is refused (duplicate prevention). | `TransferService.transfer` |
| REQ-023 | If a transfer cannot be completed (inactive account, failure while crediting), no balance changes (rollback). | `TransferService.transfer` |
| REQ-024 | A transfer amount must be strictly positive. | `TransferService.transfer`, `isTransferAllowed` |
| REQ-030 | An account is ACTIVE, BLOCKED or CLOSED; a blocked account can be reactivated, a closed one cannot. | `AccountService.block`, `activate` |
| REQ-031 | No deposit or withdrawal is accepted on a blocked or closed account. | `AccountService.deposit`, `withdraw`, `canDeposit`, `canWithdraw` |
| REQ-040 | Transfers between two accounts of the same customer are exempt from commission (0.00). | `CommissionCalculator.transferFee` |
| REQ-041 | The commission rate is 1 % up to and including 1000.00 MAD and 0.5 % above. | `CommissionCalculator.transferFee` |
| REQ-042 | The commission is at least 2.00 and at most 50.00 MAD. | `CommissionCalculator.transferFee` |
| REQ-043 | Commissions are rounded to two decimals, half-up (250.50 → 2.51). | `CommissionCalculator.transferFee`, `Money.round` |
| REQ-044 | *Deliberately under-specified*: the foreign-exchange fee estimate has no documented rate or rounding rule. | `CommissionCalculator.estimateForeignExchangeFee` |
| REQ-050 | A customer name is not null, not blank and at most 80 characters (digits: not specified). | `CustomerValidator.isValidName` |
| REQ-051 | An e-mail address has the form local-part@domain.tld. | `CustomerValidator.isValidEmail` |
| REQ-052 | A customer is valid when its name and e-mail address are valid. | `CustomerValidator.isValid` |
| REQ-060 | A newly opened account has an empty transaction history; every operation is recorded. | `Account.getHistory`, `Account.record` |

Boundary rules: zero and negative amounts are invalid; thresholds (1000.00, 5000.00, 10000.00) are inclusive;
null strings are invalid; the cap 50.00 and the floor 2.00 apply before the premium discount.

The complete requirement → class → method → test → assertion → expected behaviour → execution outcome →
GraphOracle-AI decision matrix is generated from real runs in `reports/traceability_matrix_<variant>.csv` (variant = defective or correct).
