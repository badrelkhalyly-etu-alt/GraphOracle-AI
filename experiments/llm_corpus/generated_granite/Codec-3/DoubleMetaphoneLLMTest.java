package org.apache.commons.codec.language;

import static org.junit.Assert.assertEquals;

import org.junit.Test;

public class DoubleMetaphoneLLMTest {

    @Test
    public void testHandleG() {
        DoubleMetaphoneResult result = new DoubleMetaphoneResult();
        int index = 0;
        boolean slavoGermanic = false;

        // Test case 1: 'G' followed by 'H'
        String value = "GH";
        index = DoubleMetaphone.handleG(value, result, index, slavoGermanic);
        assertEquals("GH", result.toString());
        assertEquals(2, index);

        // Test case 2: 'G' followed by 'N'
        value = "GN";
        index = DoubleMetaphone.handleG(value, result, index, slavoGermanic);
        assertEquals("KN", result.toString());
        assertEquals(2, index);

        // Test case 3: 'G' followed by 'LI'
        value = "GLI";
        index = DoubleMetaphone.handleG(value, result, index, slavoGermanic);
        assertEquals("KL", result.toString());
        assertEquals(2, index);

        // Test case 4: 'G' at the beginning followed by 'Y' or 'ER'
        value = "GY";
        index = DoubleMetaphone.handleG(value, result, index, slavoGermanic);
        assertEquals("K", result.toString());
        assertEquals(2, index);

        // Test case 5: 'G' followed by 'E' or 'I' or 'Y'
        value = "GE";
        index = DoubleMetaphone.handleG(value, result, index, slavoGermanic);
        assertEquals("J", result.toString());
        assertEquals(2, index);

        // Test case 6: 'G' followed by any other character
        value = "G";
        index = DoubleMetaphone.handleG(value, result, index, slavoGermanic);
        assertEquals("K", result.toString());
        assertEquals(1, index);
    }
}
