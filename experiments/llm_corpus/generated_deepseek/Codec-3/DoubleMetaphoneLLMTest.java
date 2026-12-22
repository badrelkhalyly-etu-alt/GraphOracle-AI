package org.apache.commons.codec.language;

import org.apache.commons.codec.language.DoubleMetaphone;
import org.apache.commons.codec.language.DoubleMetaphoneResult;
import org.junit.Test;
import static org.junit.Assert.*;

public class DoubleMetaphoneLLMTest {

    @Test
    public void testHandleG() {
        DoubleMetaphone doubleMetaphone = new DoubleMetaphone();
        DoubleMetaphoneResult result = new DoubleMetaphoneResult();

        // Test case where G is followed by H
        int index = doubleMetaphone.handleG("TESTGH", result, 0, false);
        assertEquals(2, index);
        assertEquals("K", result.toString());

        // Test case where G is followed by N
        result.clear();
        index = doubleMetaphone.handleG("TESTGN", result, 0, false);
        assertEquals(2, index);
        assertEquals("KN", result.toString());

        // Test case where G is followed by L
        result.clear();
        index = doubleMetaphone.handleG("TESTGL", result, 0, false);
        assertEquals(2, index);
        assertEquals("KL", result.toString());

        // Test case where G is at the beginning and followed by Y or EY
        result.clear();
        index = doubleMetaphone.handleG("TESTY", result, 0, false);
        assertEquals(2, index);
        assertEquals("K", result.toString());

        // Test case where G is followed by ER
        result.clear();
        index = doubleMetaphone.handleG("TESTGER", result, 0, false);
        assertEquals(2, index);
        assertEquals("K", result.toString());

        // Test case where G is followed by Y
        result.clear();
        index = doubleMetaphone.handleG("TESTGY", result, 0, false);
        assertEquals(2, index);
        assertEquals("K", result.toString());

        // Test case where G is followed by E, I, Y
        result.clear();
        index = doubleMetaphone.handleG("TESTGE", result, 0, false);
        assertEquals(2, index);
        assertEquals("J", result.toString());

        // Test case where G is followed by G
        result.clear();
        index = doubleMetaphone.handleG("TESTGG", result, 0, false);
        assertEquals(2, index);
        assertEquals("K", result.toString());
    }
}
