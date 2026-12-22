package org.apache.commons.cli;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertTrue;

import java.util.ArrayList;
import java.util.List;

import org.junit.Test;

public class OptionsLLMTest {

    @Test
    public void test_getMatchingOptions_partialName() {
        Options options = new Options();
        options.addOption("abc", false, "a");
        options.addOption("abcd", false, "b");
        options.addOption("abce", false, "c");
        options.addOption("def", false, "d");
        options.addOption("defg", false, "e");
        options.addOption("defgh", false, "f");

        List<String> matchingOpts = options.getMatchingOptions("ab");
        assertEquals(3, matchingOpts.size());
        assertTrue(matchingOpts.contains("abc"));
        assertTrue(matchingOpts.contains("abcd"));
        assertTrue(matchingOpts.contains("abce"));
    }

    @Test
    public void test_getMatchingOptions_noMatch() {
        Options options = new Options();
        options.addOption("abc", false, "a");
        options.addOption("abcd", false, "b");
        options.addOption("abce", false, "c");
        options.addOption("def", false, "d");
        options.addOption("defg", false, "e");
        options.addOption("defgh", false, "f");

        List<String> matchingOpts = options.getMatchingOptions("xyz");
        assertEquals(0, matchingOpts.size());
    }
}
