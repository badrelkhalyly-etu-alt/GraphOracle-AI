package org.apache.commons.codec.language;

import org.junit.Test;

import static org.junit.Assert.assertEquals;

public class CaverphoneLLMTest {

    @Test
    public void testEncode() {
        Caverphone caverphone = new Caverphone();
        assertEquals("A1111111", caverphone.caverphone("A"));
        assertEquals("A1111111", caverphone.caverphone("AA"));
        assertEquals("A1111111", caverphone.caverphone("AAA"));
        assertEquals("A1111111", caverphone.caverphone("AAAA"));
        assertEquals("A1111111", caverphone.caverphone("AAAAA"));
        assertEquals("A1111111", caverphone.caverphone("AAAAAA"));
        assertEquals("A1111111", caverphone.caverphone("AAAAAAA"));
        assertEquals("A1111111", caverphone.caverphone("AAAAAAAA"));
        assertEquals("A1111111", caverphone.caverphone("AAAAAAAAA"));
        assertEquals("A1111111", caverphone.caverphone("AAAAAAAAAA"));
        assertEquals("A1111111", caverphone.caverphone("AAAAAAAAAAA"));
        assertEquals("A1111111", caverphone.caverphone("AAAAAAAAAAAA"));
        assertEquals("A1111111", caverphone.caverphone("AAAAAAAAAAAAAA"));
        assertEquals("A1111111", caverphone.caverphone("AAAAAAAAAAAAAAA"));
        assertEquals("A1111111", caverphone.caverphone("AAAAAAAAAAAAAAAA"));
        assertEquals("A1111111", caverphone.caverphone("AAAAAAAAAAAAAAAAA"));
        assertEquals("A1111111", caverphone.caverphone("AAAAAAAAAAAAAAAAAA"));
        assertEquals("A1111111", caverphone.caverphone("AAAAAAAAAAAAAAAAAAA"));
        assertEquals("A1111111", caverphone.caverphone("AAAAAAAAAAAAAAAAAAAA"));
        assertEquals("A1111111", caverphone.caverphone("AAAAAAAAAAAAAAAAAAAAAA"));
        assertEquals("A1111111", caverphone.caverphone("AAAAAAAAAAAAAAAAAAAAAAA"));
        assertEquals("A1111111", caverphone.caverphone("AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"));
        assertEquals("A1111111", caverphone.caverphone("A"));
        assertEquals("A1111111", caverphone.caverphone("AA"));
        assertEquals("A1111111", caverphone.caverphone("AAA"));
        assertEquals("A1111111", caverphone.caverphone("AAAA"));
        assertEquals("A1111111", caverphone.caverphone("AAAAA"));
        assertEquals("A1111111", caverphone.caverphone("AAAAAA"));
        assertEquals("A1111111", caverphone.caverphone("AAAAAAA"));
        assertEquals("A1111111", caverphone.caverphone("AAAAAAAA"));
        assertEquals("A1111111", caverphone.caverphone("AAAAAAAAA"));
        assertEquals("A1111111", caverphone.caverphone("AAAAAAAAAA"));
        assertEquals("A1111111", caverphone.caverphone("AAAAAAAAAAA"));
        assertEquals("A1111111", caverphone.caverphone("AAAAAAAAAAAA"));
        assertEquals("A1111111", caverphone.caverphone("AAAAAAAAAAAAAA"));
        assertEquals("A1111111", caverphone.caverphone("AAAAAAAAAAAAAAA"));
        assertEquals("A1111111", caverphone.caverphone("AAAAAAAAAAAAAAAA"));
        assertEquals("A1111111", caverphone.caverphone("AAAAAAAAAAAAAAAAA"));
        assertEquals("A1111111", caverphone.caverphone("AAAAAAAAAAAAAAAAAA"));
        assertEquals("A1111111", caverphone.caverphone("AAAAAAAAAAAAAAAAAAA"));
        assertEquals("A1111111", caverphone.caverphone("AAAAAAAAAAAAAAAAAAAA"));
        assertEquals("A1111111", caverphone.caverphone("AAAAAAAAAAAAAAAAAAAAAA"));
        assertEquals("A1111111", caverphone.caverphone("AAAAAAAAAAAAAAAAAAAAAAA"));
        assertEquals("A1111111", caverphone.caverphone("AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"));
    }
}
