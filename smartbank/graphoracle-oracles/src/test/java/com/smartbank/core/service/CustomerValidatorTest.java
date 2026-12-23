package com.smartbank.core.service;

import org.junit.Test;

import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertTrue;

/** Demonstration oracles for CustomerValidator (JUnit 4, compatible with the GraphOracle-AI analyzer). */
public class CustomerValidatorTest {

    private final CustomerValidator validator = new CustomerValidator();

    @Test
    public void wellFormedEmailIsValid() {
        assertTrue(validator.isValidEmail("amina.idrissi@example.ma"));
    }

    @Test
    public void emailWithoutAtSignIsInvalid() {
        assertFalse(validator.isValidEmail("amina.example.ma"));
    }

    @Test
    public void nullEmailIsInvalid() {
        assertFalse(validator.isValidEmail(null));
    }

    @Test
    public void emailWithoutTopLevelDomainIsValid() {
        assertTrue(validator.isValidEmail("amina@example"));
    }

    @Test
    public void blankNameIsInvalid() {
        assertFalse(validator.isValidName("   "));
    }

    @Test
    public void nameWithDigitsIsValid() {
        assertTrue(validator.isValidName("Amina Idrissi 2"));
    }
}
