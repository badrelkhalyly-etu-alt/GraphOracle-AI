package org.apache.commons.codec.language;

import org.junit.Test;

import static org.junit.Assert.assertEquals;

public class SoundexLLMTest {

    @Test
    public void testSoundex() {
        Soundex soundex = new Soundex();
        assertEquals("A26", soundex.encode("Alan"));
        assertEquals("A26", soundex.encode("Alfred"));
        assertEquals("A26", soundex.encode("Alice"));
        assertEquals("A26", soundex.encode("Alices"));
        assertEquals("A26", soundex.encode("Alistair"));
        assertEquals("A26", soundex.encode("Alyssa"));
        assertEquals("A26", soundex.encode("Allysa"));
        assertEquals("A26", soundex.encode("Allysse"));
        assertEquals("A26", soundex.encode("Allysa"));
        assertEquals("A26", soundex.encode("Allysse"));
        assertEquals("A26", soundex.encode("Allysa"));
        assertEquals("A26", soundex.encode("Allysse"));
        assertEquals("A26", soundex.encode("Allysa"));
        assertEquals("A26", soundex.encode("Allysse"));
        assertEquals("A26", soundex.encode("Allysa"));
        assertEquals("A26", soundex.encode("Allysse"));
    }
}
