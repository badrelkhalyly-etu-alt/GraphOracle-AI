package com.smartbank.app.domain;

import jakarta.persistence.Entity;
import jakarta.persistence.Id;
import jakarta.validation.constraints.Email;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;

@Entity
public class CustomerEntity {
    @Id
    private String id;
    @NotBlank @Size(max = 80)
    private String fullName;
    @NotBlank @Email
    private String email;
    private boolean premium;

    protected CustomerEntity() {
    }

    public CustomerEntity(String id, String fullName, String email, boolean premium) {
        this.id = id; this.fullName = fullName; this.email = email; this.premium = premium;
    }

    public String getId() { return id; }
    public String getFullName() { return fullName; }
    public String getEmail() { return email; }
    public boolean isPremium() { return premium; }
    public void setFullName(String v) { fullName = v; }
    public void setEmail(String v) { email = v; }
    public void setPremium(boolean v) { premium = v; }
}
