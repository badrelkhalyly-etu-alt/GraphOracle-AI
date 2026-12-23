package com.smartbank.app.web;

import com.smartbank.app.domain.AccountEntity;
import com.smartbank.app.domain.CustomerEntity;
import com.smartbank.app.domain.TransactionEntity;
import com.smartbank.app.service.BankingFacade;
import io.swagger.v3.oas.annotations.Operation;
import jakarta.validation.Valid;
import jakarta.validation.constraints.DecimalMin;
import jakarta.validation.constraints.Email;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.math.BigDecimal;
import java.util.List;
import java.util.Map;

/** REST API (documented at /swagger-ui.html). */
@RestController
@RequestMapping("/api")
public class ApiController {
    private final BankingFacade bank;

    public ApiController(BankingFacade bank) { this.bank = bank; }

    public record CustomerRequest(@NotBlank String id, @NotBlank String fullName, @NotBlank @Email String email, boolean premium) { }
    public record AmountRequest(@NotNull @DecimalMin(value = "0.01") BigDecimal amount) { }
    public record TransferRequest(@NotBlank String from, @NotBlank String to, @NotNull @DecimalMin(value = "0.01") BigDecimal amount, @NotBlank String reference) { }
    public record AccountRequest(@NotBlank String number, @NotBlank String customerId, @NotNull BigDecimal openingBalance) { }

    @Operation(summary = "List customers") @GetMapping("/customers")
    public List<CustomerEntity> customers() { return bank.customers(); }

    @Operation(summary = "Create or update a customer (REQ-050..052)") @PutMapping("/customers")
    public CustomerEntity saveCustomer(@Valid @RequestBody CustomerRequest r) { return bank.saveCustomer(r.id(), r.fullName(), r.email(), r.premium()); }

    @Operation(summary = "List accounts") @GetMapping("/accounts")
    public List<AccountEntity> accounts() { return bank.accounts(); }

    @Operation(summary = "Open an account") @PostMapping("/accounts")
    public AccountEntity open(@Valid @RequestBody AccountRequest r) { return bank.openAccount(r.number(), r.customerId(), r.openingBalance()); }

    @Operation(summary = "Account details and balance") @GetMapping("/accounts/{number}")
    public AccountEntity account(@PathVariable String number) { return bank.account(number); }

    @Operation(summary = "Deposit (REQ-010, REQ-031)") @PostMapping("/accounts/{number}/deposit")
    public Map<String, BigDecimal> deposit(@PathVariable String number, @Valid @RequestBody AmountRequest r) { return Map.of("balance", bank.deposit(number, r.amount())); }

    @Operation(summary = "Withdrawal (REQ-001, REQ-002, REQ-011, REQ-020, REQ-031)") @PostMapping("/accounts/{number}/withdraw")
    public Map<String, BigDecimal> withdraw(@PathVariable String number, @Valid @RequestBody AmountRequest r) { return Map.of("balance", bank.withdraw(number, r.amount())); }

    @Operation(summary = "Block or reactivate an account (REQ-030)") @PostMapping("/accounts/{number}/status")
    public AccountEntity status(@PathVariable String number, @RequestParam boolean blocked) { bank.setBlocked(number, blocked); return bank.account(number); }

    @Operation(summary = "Internal transfer (REQ-003, REQ-004, REQ-021..024)") @PostMapping("/transfers")
    public Map<String, BigDecimal> transfer(@Valid @RequestBody TransferRequest r) { return Map.of("fee", bank.transfer(r.from(), r.to(), r.amount(), r.reference())); }

    @Operation(summary = "Commission quote (REQ-040..043, REQ-005)") @GetMapping("/commissions/quote")
    public Map<String, BigDecimal> quote(@RequestParam BigDecimal amount, @RequestParam(defaultValue = "false") boolean premium,
                                         @RequestParam(defaultValue = "false") boolean sameOwner) {
        return Map.of("fee", bank.quoteFee(amount, premium, sameOwner));
    }

    @Operation(summary = "Transaction history") @GetMapping("/accounts/{number}/history")
    public List<TransactionEntity> history(@PathVariable String number) { return bank.history(number); }
}
