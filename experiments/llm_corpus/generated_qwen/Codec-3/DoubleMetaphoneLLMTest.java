package org.apache.commons.codec.language;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertTrue;
import static org.junit.Assert.assertFalse;

import org.junit.Before;
import org.junit.Test;

public class DoubleMetaphoneLLMTest {

    private DoubleMetaphone doubleMetaphone;

    @Before
    public void setUp() {
        doubleMetaphone = new DoubleMetaphone();
    }

    @Test
    public void testHandleG_GH() {
        DoubleMetaphoneResult result = new DoubleMetaphoneResult();
        int index = doubleMetaphone.handleG("GHOST", result, 0, false);
        assertEquals(2, index);
        assertTrue(result.hasPrimaryCode());
        assertFalse(result.hasSecondaryCode());
        assertEquals("GS", result.getPrimaryCode());
    }

    @Test
    public void testHandleG_N() {
        DoubleMetaphoneResult result = new DoubleMetaphoneResult();
        int index = doubleMetaphone.handleG("GENTLE", result, 0, false);
        assertEquals(2, index);
        assertTrue(result.hasPrimaryCode());
        assertFalse(result.hasSecondaryCode());
        assertEquals("NT", result.getPrimaryCode());
    }

    @Test
    public void testHandleG_LI() {
        DoubleMetaphoneResult result = new DoubleMetaphoneResult();
        int index = doubleMetaphone.handleG("GLIDE", result, 0, false);
        assertEquals(2, index);
        assertTrue(result.hasPrimaryCode());
        assertFalse(result.hasSecondaryCode());
        assertEquals("KL", result.getPrimaryCode());
    }

    @Test
    public void testHandleG_Y() {
        DoubleMetaphoneResult result = new DoubleMetaphoneResult();
        int index = doubleMetaphone.handleG("GYMNAST", result, 0, false);
        assertEquals(2, index);
        assertTrue(result.hasPrimaryCode());
        assertFalse(result.hasSecondaryCode());
        assertEquals("JM", result.getPrimaryCode());
    }

    @Test
    public void testHandleG_ER() {
        DoubleMetaphoneResult result = new DoubleMetaphoneResult();
        int index = doubleMetaphone.handleG("GERMAN", result, 0, false);
        assertEquals(2, index);
        assertTrue(result.hasPrimaryCode());
        assertFalse(result.hasSecondaryCode());
        assertEquals("JR", result.getPrimaryCode());
    }

    @Test
    public void testHandleG_EI() {
        DoubleMetaphoneResult result = new DoubleMetaphoneResult();
        int index = doubleMetaphone.handleG("GEISLER", result, 0, false);
        assertEquals(2, index);
        assertTrue(result.hasPrimaryCode());
        assertFalse(result.hasSecondaryCode());
        assertEquals("JS", result.getPrimaryCode());
    }

    @Test
    public void testHandleG_AGGI() {
        DoubleMetaphoneResult result = new DoubleMetaphoneResult();
        int index = doubleMetaphone.handleG("AGGISI", result, 0, false);
        assertEquals(2, index);
        assertTrue(result.hasPrimaryCode());
        assertFalse(result.hasSecondaryCode());
        assertEquals("KS", result.getPrimaryCode());
    }

    @Test
    public void testHandleG_G() {
        DoubleMetaphoneResult result = new DoubleMetaphoneResult();
        int index = doubleMetaphone.handleG("GGT", result, 0, false);
        assertEquals(2, index);
        assertTrue(result.hasPrimaryCode());
        assertFalse(result.hasSecondaryCode());
        assertEquals("GT", result.getPrimaryCode());
    }

    @Test
    public void testHandleG_Default() {
        DoubleMetaphoneResult result = new DoubleMetaphoneResult();
        int index = doubleMetaphone.handleG("GUN", result, 0, false);
        assertEquals(1, index);
        assertTrue(result.hasPrimaryCode());
        assertFalse(result.hasSecondaryCode());
        assertEquals("GN", result.getPrimaryCode());
    }
}
