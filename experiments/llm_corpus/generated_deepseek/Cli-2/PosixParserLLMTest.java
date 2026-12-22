package org.apache.commons.cli;

import org.apache.commons.cli.Option;
import org.junit.Before;
import org.junit.Test;

import java.util.ArrayList;
import java.util.List;

import static org.junit.Assert.assertEquals;
import static org.mockito.Mockito.*;

public class PosixParserLLMTest {

    private PosixParserLLM parser;
    private Option option;
    private List<String> tokens;

    @Before
    public void setUp() {
        parser = new PosixParserLLM();
        option = mock(Option.class);
        tokens = new ArrayList<>();
        parser.options.put("o", option);
        parser.tokens = tokens;
    }

    @Test
    public void testBurstToken() {
        when(option.hasArg()).thenReturn(true);
        parser.burstToken("-oarg", false);
        assertEquals(2, tokens.size());
        assertEquals("-o", tokens.get(0));
        assertEquals("arg", tokens.get(1));

        when(option.hasArg()).thenReturn(false);
        parser.burstToken("-o", false);
        assertEquals(1, tokens.size());
        assertEquals("-o", tokens.get(0));

        parser.burstToken("--nonOption", true);
        assertEquals(2, tokens.size());
        assertEquals("--nonOption", tokens.get(0));
        assertEquals("nonOption", tokens.get(1));

        when(option.hasArg()).thenReturn(true);
        parser.burstToken("-oargarg", true);
        assertEquals(3, tokens.size());
        assertEquals("-o", tokens.get(0));
        assertEquals("arg", tokens.get(1));
        assertEquals("argarg", tokens.get(2));
    }
}
