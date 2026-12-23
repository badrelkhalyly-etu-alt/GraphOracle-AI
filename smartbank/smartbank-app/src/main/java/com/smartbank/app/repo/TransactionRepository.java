package com.smartbank.app.repo;

import com.smartbank.app.domain.TransactionEntity;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.List;

public interface TransactionRepository extends JpaRepository<TransactionEntity, Long> {
    List<TransactionEntity> findByAccountNumberOrderByIdDesc(String accountNumber);
    List<TransactionEntity> findTop20ByOrderByIdDesc();
    boolean existsByReference(String reference);
}
