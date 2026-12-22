package org.apache.commons.codec.language;

import org.junit.Test;
import static org.junit.Assert.*;
import org.apache.commons.codec.language.Soundex;

public class SoundexLLMTest {

    @Test
    public void testGetMappingCode() {
        Soundex soundex = new Soundex();

        // Test with a character that is not mapped
        try {
            soundex.getMappingCode("TEST", 1);
            fail("Expected IllegalArgumentException");
        } catch (IllegalArgumentException e) {
            // Expected exception
        }

        // Test with a valid character
        assertEquals('T', soundex.getMappingCode("TEST", 0));

        // Test with a character that is mapped but not part of a group
        assertEquals('3', soundex.getMappingCode("TEST", 2));

        // Test with a character that is mapped and part of a group
        assertEquals('0', soundex.getMappingCode("WHITE", 2));

        // Test with a character that is mapped and part of a group but not separated by H or W
        assertEquals('5', soundex.getMappingCode("WHITE", 3));
    }
}
