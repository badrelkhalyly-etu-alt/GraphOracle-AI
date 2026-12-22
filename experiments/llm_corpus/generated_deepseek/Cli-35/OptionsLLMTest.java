package org.apache.commons.cli;

import org.junit.Test;
import static org.junit.Assert.*;

import java.util.List;

public class OptionsLLMTest {

    @Test
    public void testGetMatchingOptions() {
        Options options = new Options();
        options.addOption("longOpt1", "l1", false, "description 1");
        options.addOption("longOpt2", "l2", false, "description 2");
        options.addOption("longOpt3", "l3", false, "description 3");

        List<String> matchingOpts = options.getMatchingOptions("long");
        assertEquals(3, matchingOpts.size());
        assertTrue(matchingOpts.contains("longOpt1"));
        assertTrue(matchingOpts.contains("longOpt2"));
        assertTrue(matchingOpts.contains("longOpt3"));

        matchingOpts = options.getMatchingOptions("l2");
        assertEquals(1, matchingOpts.size());
        assertTrue(matchingOpts.contains("longOpt2"));

        matchingOpts = options.getMatchingOptions("nonexistent");
        assertEquals(0, matchingOpts.size());
    }
}
