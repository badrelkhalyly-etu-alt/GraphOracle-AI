package org.apache.commons.cli;

import org.junit.Test;
import static org.junit.Assert.*;

public class DefaultParserLLMTest {

    @Test
    public void testIsShortOption() {
        DefaultParser parser = new DefaultParser();
        Options options = new Options();
        options.addOption("S", false, "short option");
        options.addOption("SV", true, "short option with value");
        options.addOption("S1S2", false, "short option with multiple characters");

        assertTrue(parser.isShortOption("-S", options));
        assertTrue(parser.isShortOption("-SV", options));
        assertTrue(parser.isShortOption("-S=V", options));
        assertTrue(parser.isShortOption("-SV1=V2", options));
        assertTrue(parser.isShortOption("-S1S2", options));

        assertFalse(parser.isShortOption("--long", options));
        assertFalse(parser.isShortOption("--long=value", options));
        assertFalse(parser.isShortOption("value", options));
    }
}
