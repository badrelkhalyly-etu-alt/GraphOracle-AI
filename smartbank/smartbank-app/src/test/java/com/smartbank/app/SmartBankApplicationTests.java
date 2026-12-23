package com.smartbank.app;

import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.test.web.servlet.MockMvc;

import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

@SpringBootTest
@AutoConfigureMockMvc
class SmartBankApplicationTests {
    @Autowired MockMvc mvc;

    @Test void dashboardRenders() throws Exception { mvc.perform(get("/")).andExpect(status().isOk()); }

    @Test void withdrawalViaApi() throws Exception {
        mvc.perform(post("/api/accounts/MA-1001/withdraw").contentType("application/json").content("{\"amount\": 200.00}"))
           .andExpect(status().isOk()).andExpect(jsonPath("$.balance").value(800.00));
    }

    @Test void overdraftIsRefusedWith422() throws Exception {
        mvc.perform(post("/api/accounts/MA-1002/withdraw").contentType("application/json").content("{\"amount\": 999.00}"))
           .andExpect(status().isUnprocessableEntity()).andExpect(jsonPath("$.requirement").value("REQ-002"));
    }
}
