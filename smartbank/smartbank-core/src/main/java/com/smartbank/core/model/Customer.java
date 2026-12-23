package com.smartbank.core.model;

/**
 * Fictional bank customer. All data used by SmartBank is invented for demonstration purposes.
 */
public class Customer {
    private final String id;
    private String fullName;
    private String email;
    private boolean premium;

    public Customer(String id, String fullName, String email, boolean premium) {
        this.id = id;
        this.fullName = fullName;
        this.email = email;
        this.premium = premium;
    }

    public String getId() { return id; }
    public String getFullName() { return fullName; }
    public String getEmail() { return email; }
    public boolean isPremium() { return premium; }
    public void setFullName(String fullName) { this.fullName = fullName; }
    public void setEmail(String email) { this.email = email; }
    public void setPremium(boolean premium) { this.premium = premium; }
}
