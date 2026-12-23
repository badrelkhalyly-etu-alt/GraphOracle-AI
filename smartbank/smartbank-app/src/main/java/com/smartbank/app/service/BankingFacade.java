package com.smartbank.app.service;

import com.smartbank.app.domain.AccountEntity;
import com.smartbank.app.domain.CustomerEntity;
import com.smartbank.app.domain.TransactionEntity;
import com.smartbank.app.repo.AccountRepository;
import com.smartbank.app.repo.CustomerRepository;
import com.smartbank.app.repo.TransactionRepository;
import com.smartbank.core.exception.DuplicateTransferException;
import com.smartbank.core.exception.InvalidAmountException;
import com.smartbank.core.model.Account;
import com.smartbank.core.model.Customer;
import com.smartbank.core.model.Transaction;
import com.smartbank.core.service.AccountService;
import com.smartbank.core.service.CommissionCalculator;
import com.smartbank.core.service.CustomerValidator;
import com.smartbank.core.service.TransferService;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.math.BigDecimal;
import java.util.List;
import java.util.NoSuchElementException;

/**
 * Thin application layer: loads JPA entities, delegates every business rule to the framework-free SmartBank core
 * (the code that GraphOracle-AI analyses), and persists the result. No business rule is implemented here.
 */
@Service
public class BankingFacade {
    private final CustomerRepository customers;
    private final AccountRepository accounts;
    private final TransactionRepository transactions;
    private final AccountService accountService;
    private final TransferService transferService;
    private final CommissionCalculator commissions;
    private final CustomerValidator validator;

    public BankingFacade(CustomerRepository customers, AccountRepository accounts, TransactionRepository transactions,
                         AccountService accountService, TransferService transferService, CommissionCalculator commissions,
                         CustomerValidator validator) {
        this.customers = customers; this.accounts = accounts; this.transactions = transactions;
        this.accountService = accountService; this.transferService = transferService; this.commissions = commissions;
        this.validator = validator;
    }

    private static Customer toCore(CustomerEntity e) {
        return new Customer(e.getId(), e.getFullName(), e.getEmail(), e.isPremium());
    }

    private static Account toCore(AccountEntity e) {
        Account a = new Account(e.getNumber(), toCore(e.getOwner()), e.getBalance());
        a.setStatus(e.getStatus());
        a.addWithdrawnToday(e.getWithdrawnToday());
        return a;
    }

    private void save(AccountEntity e, Account a, int historyBefore) {
        e.setBalance(a.getBalance()); e.setStatus(a.getStatus()); e.setWithdrawnToday(a.getWithdrawnToday());
        accounts.save(e);
        List<Transaction> h = a.getHistory();
        for (Transaction t : h.subList(historyBefore, h.size())) {
            transactions.save(new TransactionEntity(a.getNumber(), t.getType(), t.getAmount(), t.getBalanceAfter(), t.getReference()));
        }
    }

    public AccountEntity account(String number) {
        return accounts.findById(number).orElseThrow(() -> new NoSuchElementException("unknown account " + number));
    }

    public List<CustomerEntity> customers() { return customers.findAll(); }
    public List<AccountEntity> accounts() { return accounts.findAll(); }
    public List<TransactionEntity> history(String number) { return transactions.findByAccountNumberOrderByIdDesc(number); }
    public List<TransactionEntity> latest() { return transactions.findTop20ByOrderByIdDesc(); }

    @Transactional
    public CustomerEntity saveCustomer(String id, String fullName, String email, boolean premium) {
        if (!validator.isValidName(fullName) || !validator.isValidEmail(email)) {
            throw new com.smartbank.core.exception.BankingException("REQ-052", "invalid customer information");
        }
        CustomerEntity c = customers.findById(id).orElse(new CustomerEntity(id, fullName, email, premium));
        c.setFullName(fullName); c.setEmail(email); c.setPremium(premium);
        return customers.save(c);
    }

    @Transactional
    public AccountEntity openAccount(String number, String customerId, BigDecimal opening) {
        CustomerEntity c = customers.findById(customerId).orElseThrow(() -> new NoSuchElementException("unknown customer " + customerId));
        return accounts.save(new AccountEntity(number, c, opening.setScale(2, java.math.RoundingMode.HALF_UP)));
    }

    @Transactional
    public BigDecimal deposit(String number, BigDecimal amount) {
        AccountEntity e = account(number); Account a = toCore(e);
        BigDecimal b = accountService.deposit(a, amount); save(e, a, 0); return b;
    }

    @Transactional
    public BigDecimal withdraw(String number, BigDecimal amount) {
        AccountEntity e = account(number); Account a = toCore(e);
        BigDecimal b = accountService.withdraw(a, amount); save(e, a, 0); return b;
    }

    @Transactional
    public void setBlocked(String number, boolean blocked) {
        AccountEntity e = account(number); Account a = toCore(e);
        if (blocked) accountService.block(a); else accountService.activate(a);
        save(e, a, 0);
    }

    /** REQ-022 across restarts: references stored in the database are refused as well. Rollback by @Transactional. */
    @Transactional
    public BigDecimal transfer(String from, String to, BigDecimal amount, String reference) {
        if (transactions.existsByReference(reference)) {
            throw new DuplicateTransferException("REQ-022", "duplicate transfer reference " + reference);
        }
        AccountEntity se = account(from), te = account(to);
        Account s = toCore(se), t = toCore(te);
        BigDecimal fee = transferService.transfer(s, t, amount, reference);
        save(se, s, 0); save(te, t, 0);
        return fee;
    }

    public BigDecimal quoteFee(BigDecimal amount, boolean premium, boolean sameOwner) {
        return commissions.transferFee(amount, premium, sameOwner);
    }
}
