package com.smartbank.app.config;

import com.smartbank.app.domain.AccountEntity;
import com.smartbank.app.domain.CustomerEntity;
import com.smartbank.app.repo.AccountRepository;
import com.smartbank.app.repo.CustomerRepository;
import org.springframework.boot.CommandLineRunner;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

import java.math.BigDecimal;

/** Loads fictional customers and accounts into the in-memory H2 database at start-up. */
@Configuration
public class DemoData {
    @Bean
    CommandLineRunner seed(CustomerRepository customers, AccountRepository accounts) {
        return args -> {
            if (customers.count() > 0) return;
            CustomerEntity amina = customers.save(new CustomerEntity("C-001", "Amina Idrissi", "amina.idrissi@example.ma", false));
            CustomerEntity youssef = customers.save(new CustomerEntity("C-002", "Youssef Benali", "youssef.benali@example.ma", true));
            CustomerEntity salma = customers.save(new CustomerEntity("C-003", "Salma Tazi", "salma.tazi@example.ma", false));
            accounts.save(new AccountEntity("MA-1001", amina, new BigDecimal("1000.00")));
            accounts.save(new AccountEntity("MA-1002", amina, new BigDecimal("250.00")));
            accounts.save(new AccountEntity("MA-2001", youssef, new BigDecimal("20000.00")));
            accounts.save(new AccountEntity("MA-3001", salma, new BigDecimal("8000.00")));
        };
    }
}
