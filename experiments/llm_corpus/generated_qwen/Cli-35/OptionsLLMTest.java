package org.apache.commons.cli;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertTrue;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertNotNull;
import static org.junit.Assert.assertNull;

import java.util.ArrayList;
import java.util.List;

import org.junit.Before;
import org.junit.Test;

public class OptionsLLMTest {

    private Options options;

    @Before
    public void setUp() {
        options = new Options();
    }

    @Test
    public void testGetMatchingOptionsPerfectMatch() {
        options.addOption("a", "alpha", false, "Alpha option");
        options.addOption("b", "beta", false, "Beta option");

        List<String> result = options.getMatchingOptions("a");

        assertNotNull(result);
        assertEquals(1, result.size());
        assertTrue(result.contains("alpha"));
    }

    @Test
    public void testGetMatchingOptionsPartialMatch() {
        options.addOption("a", "alpha", false, "Alpha option");
        options.addOption("b", "beta", false, "Beta option");

        List<String> result = options.getMatchingOptions("be");

        assertNotNull(result);
        assertEquals(1, result.size());
        assertTrue(result.contains("beta"));
    }

    @Test
    public void testGetMatchingOptionsNoMatch() {
        options.addOption("a", "alpha", false, "Alpha option");
        options.addOption("b", "beta", false, "Beta option");

        List<String> result = options.getMatchingOptions("gamma");

        assertNotNull(result);
        assertTrue(result.isEmpty());
    }

    @Test
    public void testGetMatchingOptionsEmptyInput() {
        options.addOption("a", "alpha", false, "Alpha option");
        options.addOption("b", "beta", false, "Beta option");

        List<String> result = options.getMatchingOptions("");

        assertNotNull(result);
        assertTrue(result.isEmpty());
    }

    @Test
    public void testGetMatchingOptionsNullInput() {
        options.addOption("a", "alpha", false, "Alpha option");
        options.addOption("b", "beta", false, "Beta option");

        List<String> result = options.getMatchingOptions(null);

        assertNull(result);
    }
}
