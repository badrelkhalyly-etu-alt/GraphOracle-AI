package org.apache.commons.lang.text;

import org.junit.Test;
import static org.junit.Assert.*;

public class StrBuilderLLMTest {

    @Test
    public void testContains() {
        StrBuilder strBuilder = new StrBuilder("Hello, World!");
        assertTrue(strBuilder.contains('o'));
        assertFalse(strBuilder.contains('z'));
    }
}
