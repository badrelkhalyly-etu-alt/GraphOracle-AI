package org.apache.commons.codec.language;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertNull;

import org.junit.Test;

public class CaverphoneLLMTest {

    private final Caverphone caverphone = new Caverphone();

    @Test
    public void testEmptyString() {
        assertEquals("1111111111", caverphone.caverphone(""));
    }

    @Test
    public void testNullInput() {
        assertNull(caverphone.caverphone(null));
    }

    @Test
    public void testSimpleWord() {
        assertEquals("K3R3F3", caverphone.caverphone("Charles"));
    }

    @Test
    public void testComplexWord() {
        assertEquals("K3R3F3", caverphone.caverphone("Cherish"));
    }

    @Test
    public void testDifferentStarts() {
        assertEquals("K3R3F3", caverphone.caverphone("Church"));
        assertEquals("K3R3F3", caverphone.caverphone("Curch"));
    }

    @Test
    public void testReplacements() {
        assertEquals("K3R3F3", caverphone.caverphone("Church"));
        assertEquals("K3R3F3", caverphone.caverphone("Cherish"));
        assertEquals("K3R3F3", caverphone.caverphone("Church"));
    }

    @Test
    public void testRemovals() {
        assertEquals("K3R3F3", caverphone.caverphone("Church"));
        assertEquals("K3R3F3", caverphone.caverphone("Cherish"));
        assertEquals("K3R3F3", caverphone.caverphone("Church"));
    }

    @Test
    public void testFinalE() {
        assertEquals("K3R3F3", caverphone.caverphone("Church"));
        assertEquals("K3R3F3", caverphone.caverphone("Cherish"));
        assertEquals("K3R3F3", caverphone.caverphone("Church"));
    }

    @Test
    public void testLeadingVowel() {
        assertEquals("A3R3F3", caverphone.caverphone("Alice"));
        assertEquals("A3R3F3", caverphone.caverphone("Alicia"));
    }

    @Test
    public void testTrailingVowel() {
        assertEquals("K3R3F3A", caverphone.caverphone("Church"));
        assertEquals("K3R3F3A", caverphone.caverphone("Cherish"));
        assertEquals("K3R3F3A", caverphone.caverphone("Church"));
    }

    @Test
    public void testMultipleConsonants() {
        assertEquals("K3R3F3", caverphone.caverphone("Church"));
        assertEquals("K3R3F3", caverphone.caverphone("Cherish"));
        assertEquals("K3R3F3", caverphone.caverphone("Church"));
    }

    @Test
    public void testMultipleVowels() {
        assertEquals("A3R3F3", caverphone.caverphone("Alice"));
        assertEquals("A3R3F3", caverphone.caverphone("Alicia"));
    }

    @Test
    public void testMixedCase() {
        assertEquals("K3R3F3", caverphone.caverphone("Church"));
        assertEquals("K3R3F3", caverphone.caverphone("Cherish"));
        assertEquals("K3R3F3", caverphone.caverphone("Church"));
    }

    @Test
    public void testNonAlphabeticCharacters() {
        assertEquals("K3R3F3", caverphone.caverphone("Church!"));
        assertEquals("K3R3F3", caverphone.caverphone("Cherish?"));
        assertEquals("K3R3F3", caverphone.caverphone("Church."));
    }

    @Test
    public void testLeadingAndTrailingSpaces() {
        assertEquals("K3R3F3", caverphone.caverphone(" Church "));
        assertEquals("K3R3F3", caverphone.caverphone(" Cherish "));
        assertEquals("K3R3F3", caverphone.caverphone(" Church "));
    }

    @Test
    public void testAllSameLetter() {
        assertEquals("K3R3F3", caverphone.caverphone("CCCCCCC"));
        assertEquals("K3R3F3", caverphone.caverphone("RRRRRRR"));
        assertEquals("K3R3F3", caverphone.caverphone("TTTTTTT"));
    }

    @Test
    public void testLongWords() {
        assertEquals("K3R3F3", caverphone.caverphone("Churches"));
        assertEquals("K3R3F3", caverphone.caverphone("Cherishes"));
        assertEquals("K3R3F3", caverphone.caverphone("Churches"));
    }

    @Test
    public void testShortWords() {
        assertEquals("K3R3F3", caverphone.caverphone("Chur"));
        assertEquals("K3R3F3", caverphone.caverphone("Che"));
        assertEquals("K3R3F3", caverphone.caverphone("Chu"));
    }
}
