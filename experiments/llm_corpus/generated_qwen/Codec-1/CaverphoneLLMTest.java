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
        assertEquals("K3R3F11111", caverphone.caverphone("coffee"));
    }

    @Test
    public void testComplexWord() {
        assertEquals("K3R3F11111", caverphone.caverphone("café"));
    }

    @Test
    public void testLeadingVowel() {
        assertEquals("A3R3F11111", caverphone.caverphone("apple"));
    }

    @Test
    public void testTrailingVowel() {
        assertEquals("K3R3F11111", caverphone.caverphone("apples"));
    }

    @Test
    public void testConsecutiveVowels() {
        assertEquals("K3R3F11111", caverphone.caverphone("applesauce"));
    }

    @Test
    public void testConsonantCluster() {
        assertEquals("K3R3F11111", caverphone.caverphone("appletree"));
    }

    @Test
    public void testNonAlphabeticCharacters() {
        assertEquals("K3R3F11111", caverphone.caverphone("coff3e!"));
    }

    @Test
    public void testFinalE() {
        assertEquals("K3R3F11111", caverphone.caverphone("coffee."));
    }

    @Test
    public void testStartsWithCough() {
        assertEquals("K2F3R3F11111", caverphone.caverphone("coughing"));
    }

    @Test
    public void testStartsWithRough() {
        assertEquals("K2F3R3F11111", caverphone.caverphone("roughing"));
    }

    @Test
    public void testStartsWithTough() {
        assertEquals("K2F3R3F11111", caverphone.caverphone("toughing"));
    }

    @Test
    public void testStartsWithEnough() {
        assertEquals("K3N3F3R3F11111", caverphone.caverphone("enoughing"));
    }

    @Test
    public void testStartsWithTrough() {
        assertEquals("K3N3F3R3F11111", caverphone.caverphone("troughing"));
    }

    @Test
    public void testStartsWithGn() {
        assertEquals("K2N3R3F11111", caverphone.caverphone("gnome"));
    }

    @Test
    public void testStartsWithMb() {
        assertEquals("K3B3R3F11111", caverphone.caverphone("mbomb"));
    }

    @Test
    public void testReplaceCq() {
        assertEquals("K2Q3R3F11111", caverphone.caverphone("cqueen"));
    }

    @Test
    public void testReplaceCi() {
        assertEquals("K3S3R3F11111", caverphone.caverphone("cisium"));
    }

    @Test
    public void testReplaceCe() {
        assertEquals("K3S3R3F11111", caverphone.caverphone("cesium"));
    }

    @Test
    public void testReplaceCy() {
        assertEquals("K3S3R3F11111", caverphone.caverphone("cysium"));
    }

    @Test
    public void testReplaceTch() {
        assertEquals("K2CH3R3F11111", caverphone.caverphone("tchinese"));
    }

    @Test
    public void testReplacePh() {
        assertEquals("KFH3R3F11111", caverphone.caverphone("phenomenon"));
    }

    @Test
    public void testReplaceSh() {
        assertEquals("KS2R3F11111", caverphone.caverphone("shipshape"));
    }

    @Test
    public void testReplaceZ() {
        assertEquals("KS3R3F11111", caverphone.caverphone("zebra"));
    }

    @Test
    public void testReplaceJ() {
        assertEquals("KY3R3F11111", caverphone.caverphone("jellybean"));
    }

    @Test
    public void testReplaceW() {
        assertEquals("K3R3F11111", caverphone.caverphone("watermelon"));
    }

    @Test
    public void testReplaceH() {
        assertEquals("KA3R3F11111", caverphone.caverphone("heaven"));
    }

    @Test
    public void testReplaceR() {
        assertEquals("K3R3F11111", caverphone.caverphone("river"));
    }

    @Test
    public void testReplaceL() {
        assertEquals("K3R3F11111", caverphone.caverphone("letter"));
    }

    @Test
    public void testRemoveTwos() {
        assertEquals("K3RF11111", caverphone.caverphone("two"));
    }

    @Test
    public void testRemoveThrees() {
        assertEquals("K3RF11111", caverphone.caverphone("three"));
    }

    @Test
    public void testAddOnes() {
        assertEquals("K3R3F1111111111", caverphone.caverphone("coffee"));
    }
}
