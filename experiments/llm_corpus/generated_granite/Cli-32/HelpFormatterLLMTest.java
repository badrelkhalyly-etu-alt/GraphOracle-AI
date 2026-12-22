package org.apache.commons.cli;

import static org.junit.Assert.assertEquals;

import org.junit.Test;

public class HelpFormatterLLMTest {

    @Test
    public void testFindWrapPos() {
        HelpFormatter formatter = new HelpFormatter();
        String text = "This is a test string";
        int width = 10;
        int startPos = 0;
        int expected = 10;
        int actual = formatter.findWrapPos(text, width, startPos);
        assertEquals(expected, actual);
    }
}
