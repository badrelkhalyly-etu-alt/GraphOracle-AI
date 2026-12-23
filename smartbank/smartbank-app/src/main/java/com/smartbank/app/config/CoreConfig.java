package com.smartbank.app.config;

import com.smartbank.core.service.AccountService;
import com.smartbank.core.service.CommissionCalculator;
import com.smartbank.core.service.CustomerValidator;
import com.smartbank.core.service.TransferService;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

/** Exposes the framework-free SmartBank core services as Spring beans. */
@Configuration
public class CoreConfig {
    @Bean AccountService accountService() { return new AccountService(); }
    @Bean CommissionCalculator commissionCalculator() { return new CommissionCalculator(); }
    @Bean TransferService transferService(CommissionCalculator c) { return new TransferService(c); }
    @Bean CustomerValidator customerValidator() { return new CustomerValidator(); }
}
