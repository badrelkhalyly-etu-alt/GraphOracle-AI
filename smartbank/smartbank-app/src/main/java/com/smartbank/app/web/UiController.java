package com.smartbank.app.web;

import com.smartbank.app.service.BankingFacade;
import com.smartbank.core.exception.BankingException;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.ModelAttribute;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.servlet.mvc.support.RedirectAttributes;

import java.math.BigDecimal;
import java.util.NoSuchElementException;
import java.util.function.Supplier;

/** Thymeleaf user interface. */
@Controller
public class UiController {
    private final BankingFacade bank;
    private final String profile;

    public UiController(BankingFacade bank, @Value("${spring.profiles.active:correct}") String profile) {
        this.bank = bank; this.profile = profile;
    }

    @ModelAttribute("profile") String profile() { return profile; }

    @GetMapping("/") String dashboard(Model m) {
        m.addAttribute("accounts", bank.accounts()); m.addAttribute("customers", bank.customers()); m.addAttribute("latest", bank.latest());
        m.addAttribute("total", bank.accounts().stream().map(a -> a.getBalance()).reduce(BigDecimal.ZERO, BigDecimal::add));
        return "dashboard";
    }

    @GetMapping("/customers") String customers(Model m) { m.addAttribute("customers", bank.customers()); return "customers"; }

    @PostMapping("/customers") String saveCustomer(@RequestParam String id, @RequestParam String fullName, @RequestParam String email,
                                                   @RequestParam(defaultValue = "false") boolean premium, RedirectAttributes ra) {
        return run(ra, "/customers", () -> "Customer " + bank.saveCustomer(id, fullName, email, premium).getId() + " saved");
    }

    @GetMapping("/accounts") String accounts(Model m) { m.addAttribute("accounts", bank.accounts()); m.addAttribute("customers", bank.customers()); return "accounts"; }

    @PostMapping("/accounts") String open(@RequestParam String number, @RequestParam String customerId, @RequestParam BigDecimal openingBalance, RedirectAttributes ra) {
        return run(ra, "/accounts", () -> "Account " + bank.openAccount(number, customerId, openingBalance).getNumber() + " opened");
    }

    @PostMapping("/accounts/status") String status(@RequestParam String number, @RequestParam boolean blocked, RedirectAttributes ra) {
        return run(ra, "/accounts", () -> { bank.setBlocked(number, blocked); return "Account " + number + (blocked ? " blocked" : " reactivated"); });
    }

    @GetMapping("/operations") String operations(Model m) { m.addAttribute("accounts", bank.accounts()); return "operations"; }

    @PostMapping("/operations") String operate(@RequestParam String number, @RequestParam String kind, @RequestParam BigDecimal amount, RedirectAttributes ra) {
        return run(ra, "/operations", () -> "New balance of " + number + ": " +
                ("deposit".equals(kind) ? bank.deposit(number, amount) : bank.withdraw(number, amount)) + " MAD");
    }

    @GetMapping("/transfer") String transfer(Model m) { m.addAttribute("accounts", bank.accounts()); return "transfer"; }

    @PostMapping("/transfer") String doTransfer(@RequestParam String from, @RequestParam String to, @RequestParam BigDecimal amount,
                                                @RequestParam String reference, RedirectAttributes ra) {
        return run(ra, "/transfer", () -> "Transfer " + reference + " executed, commission " + bank.transfer(from, to, amount, reference) + " MAD");
    }

    @GetMapping("/commissions") String commissions(Model m, @RequestParam(required = false) BigDecimal amount,
                                                   @RequestParam(defaultValue = "false") boolean premium, @RequestParam(defaultValue = "false") boolean sameOwner) {
        if (amount != null) { m.addAttribute("amount", amount); m.addAttribute("fee", bank.quoteFee(amount, premium, sameOwner)); }
        m.addAttribute("premium", premium); m.addAttribute("sameOwner", sameOwner);
        return "commissions";
    }

    @GetMapping("/history") String history(Model m, @RequestParam(required = false) String number) {
        m.addAttribute("accounts", bank.accounts());
        if (number != null) { m.addAttribute("number", number); m.addAttribute("rows", bank.history(number)); }
        return "history";
    }

    @GetMapping("/verification") String verification() { return "verification"; }

    private String run(RedirectAttributes ra, String target, Supplier<String> action) {
        try {
            ra.addFlashAttribute("ok", action.get());
        } catch (BankingException | NoSuchElementException e) {
            ra.addFlashAttribute("error", e.getMessage());
        }
        return "redirect:" + target;
    }
}
