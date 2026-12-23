# Intentional defects of the `defective` variant

The defective variant (`smartbank-core/src/defective/java`) is the correct source with the eight changes below,
recorded in `defects.patch` (`diff -ru src/main/java src/defective/java`). It plays the role of the "buggy version"
of a Defects4J bug: the correct variant is the reference used only to label oracles, never as model input.

| ID | Class · method | Defect | Requirement violated | Observable effect |
|---|---|---|---|---|
| D1 | `CommissionCalculator.REDUCED_RATE` | 0.75 % instead of 0.5 % above 1000.00 | REQ-041 | 2000.00 costs 15.00 instead of 10.00 |
| D2 | `AccountService.withdraw` | only 75 % of the amount is debited | REQ-001 | 1000.00 − 200.00 gives 850.00 instead of 800.00 |
| D3 | `AccountService.withdraw`, `canWithdraw` | `>=` instead of `>` on the daily limit | REQ-020 | exactly 5000.00 is refused |
| D4 | `TransferService.transfer`, `isTransferAllowed` | funds check removed | REQ-021 | transfers without funds for amount + commission are accepted |
| D5 | `CommissionCalculator.transferFee` | HALF_DOWN instead of HALF_UP | REQ-043 | 250.50 costs 2.50 instead of 2.51 |
| D6 | `AccountService.deposit`, `canDeposit` | only CLOSED is refused, BLOCKED is ignored | REQ-031 | deposits on a blocked account are accepted |
| D7 | `TransferService.MAX_TRANSFER` | 5000.00 instead of 10000.00 | REQ-004 | 8000.00 and 10000.00 are refused |
| D8 | `CommissionCalculator.PREMIUM_DISCOUNT` | 10 % instead of 50 % | REQ-005 | premium 2000.00 costs 13.50 instead of 5.00 |

The defective source contains no marker comment, so that nothing in the analysed code hints at the defects.
