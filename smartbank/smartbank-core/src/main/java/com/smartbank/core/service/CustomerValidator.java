package com.smartbank.core.service;

import com.smartbank.core.model.Customer;

import java.util.regex.Pattern;

/**
 * Validation of customer information (REQ-050 to REQ-052).
 */
public class CustomerValidator {

    private static final Pattern EMAIL = Pattern.compile("^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\\.[A-Za-z]{2,}$");

    /**
     * Checks a customer's full name (REQ-050).
     *
     * @return {@code true} if the name is not null, not blank and at most 80 characters long, {@code false} otherwise
     */
    public boolean isValidName(String fullName) {
        return fullName != null && !fullName.trim().isEmpty() && fullName.trim().length() <= 80;
    }

    /**
     * Checks an e-mail address (REQ-051). Example: "amina.idrissi@example.ma" is valid, "amina.example.ma" is not.
     *
     * @return {@code true} if the address is not null and has the form local-part@domain.tld, {@code false} otherwise
     */
    public boolean isValidEmail(String email) {
        return email != null && EMAIL.matcher(email).matches();
    }

    /**
     * Validates a whole customer record (REQ-052).
     *
     * @return {@code true} if the customer is not null and both its name and e-mail address are valid
     */
    public boolean isValid(Customer customer) {
        return customer != null && isValidName(customer.getFullName()) && isValidEmail(customer.getEmail());
    }
}
