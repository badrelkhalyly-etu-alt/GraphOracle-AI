package org.apache.commons.csv;

import org.junit.Test;
import org.junit.Assert;
import org.mockito.Mockito;

import java.io.IOException;
import java.io.Reader;

public class LexerLLMTest {

    @Test
    public void testReadEscape_CR() throws IOException {
        Reader mockReader = Mockito.mock(Reader.class);
        Mockito.when(mockReader.read()).thenReturn(Lexer.CR);
        Lexer lexer = new Lexer(mockReader);
        Assert.assertEquals(Lexer.CR, lexer.readEscape());
    }

    @Test
    public void testReadEscape_LF() throws IOException {
        Reader mockReader = Mockito.mock(Reader.class);
        Mockito.when(mockReader.read()).thenReturn(Lexer.LF);
        Lexer lexer = new Lexer(mockReader);
        Assert.assertEquals(Lexer.LF, lexer.readEscape());
    }

    @Test
    public void testReadEscape_TAB() throws IOException {
        Reader mockReader = Mockito.mock(Reader.class);
        Mockito.when(mockReader.read()).thenReturn(Lexer.TAB);
        Lexer lexer = new Lexer(mockReader);
        Assert.assertEquals(Lexer.TAB, lexer.readEscape());
    }

    @Test
    public void testReadEscape_BACKSPACE() throws IOException {
        Reader mockReader = Mockito.mock(Reader.class);
        Mockito.when(mockReader.read()).thenReturn(Lexer.BACKSPACE);
        Lexer lexer = new Lexer(mockReader);
        Assert.assertEquals(Lexer.BACKSPACE, lexer.readEscape());
    }

    @Test
    public void testReadEscape_FF() throws IOException {
        Reader mockReader = Mockito.mock(Reader.class);
        Mockito.when(mockReader.read()).thenReturn(Lexer.FF);
        Lexer lexer = new Lexer(mockReader);
        Assert.assertEquals(Lexer.FF, lexer.readEscape());
    }

    @Test(expected = IOException.class)
    public void testReadEscape_EOF() throws IOException {
        Reader mockReader = Mockito.mock(Reader.class);
        Mockito.when(mockReader.read()).thenReturn(Lexer.END_OF_STREAM);
        Lexer lexer = new Lexer(mockReader);
        lexer.readEscape();
    }

    @Test
    public void testReadEscape_Default() throws IOException {
        Reader mockReader = Mockito.mock(Reader.class);
        Mockito.when(mockReader.read()).thenReturn('a');
        Lexer lexer = new Lexer(mockReader);
        Assert.assertEquals('a', lexer.readEscape());
    }
}
