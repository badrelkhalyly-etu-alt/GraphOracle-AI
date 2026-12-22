package org.apache.commons.csv;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertTrue;
import static org.mockito.Mockito.*;

import java.io.IOException;
import java.io.StringReader;

import org.junit.Before;
import org.junit.Test;
import org.mockito.Mock;
import org.mockito.MockitoAnnotations;

public class LexerLLMTest {

    @Mock
    private ExtendedBufferedReader mockIn;

    private Lexer lexer;

    @Before
    public void setUp() {
        MockitoAnnotations.initMocks(this);
        lexer = new Lexer(mockIn);
    }

    @Test
    public void testReadEscape_R() throws IOException {
        when(mockIn.read()).thenReturn('r');
        assertEquals(CR, lexer.readEscape());
    }

    @Test
    public void testReadEscape_N() throws IOException {
        when(mockIn.read()).thenReturn('n');
        assertEquals(LF, lexer.readEscape());
    }

    @Test
    public void testReadEscape_T() throws IOException {
        when(mockIn.read()).thenReturn('t');
        assertEquals(TAB, lexer.readEscape());
    }

    @Test
    public void testReadEscape_B() throws IOException {
        when(mockIn.read()).thenReturn('b');
        assertEquals(BACKSPACE, lexer.readEscape());
    }

    @Test
    public void testReadEscape_F() throws IOException {
        when(mockIn.read()).thenReturn('f');
        assertEquals(FF, lexer.readEscape());
    }

    @Test
    public void testReadEscape_CR() throws IOException {
        when(mockIn.read()).thenReturn(CR);
        assertEquals(CR, lexer.readEscape());
    }

    @Test
    public void testReadEscape_LF() throws IOException {
        when(mockIn.read()).thenReturn(LF);
        assertEquals(LF, lexer.readEscape());
    }

    @Test
    public void testReadEscape_FF() throws IOException {
        when(mockIn.read()).thenReturn(FF);
        assertEquals(FF, lexer.readEscape());
    }

    @Test
    public void testReadEscape_TAB() throws IOException {
        when(mockIn.read()).thenReturn(TAB);
        assertEquals(TAB, lexer.readEscape());
    }

    @Test
    public void testReadEscape_BACKSPACE() throws IOException {
        when(mockIn.read()).thenReturn(BACKSPACE);
        assertEquals(BACKSPACE, lexer.readEscape());
    }

    @Test(expected = IOException.class)
    public void testReadEscape_EndOfStream() throws IOException {
        when(mockIn.read()).thenReturn(END_OF_STREAM);
        lexer.readEscape();
    }

    @Test
    public void testReadEscape_UnexpectedCharacter() throws IOException {
        when(mockIn.read()).thenReturn('x');
        assertEquals('x', lexer.readEscape());
    }
}
