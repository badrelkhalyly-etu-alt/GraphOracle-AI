package org.apache.commons.lang.text;

import org.junit.Test;
import static org.junit.Assert.*;

public class StrBuilderLLMTest {

    @Test
    public void testContains_CharExists() {
        StrBuilder sb = new StrBuilder("Hello");
        assertTrue(sb.contains('e'));
    }

    @Test
    public void testContains_CharDoesNotExist() {
        StrBuilder sb = new StrBuilder("Hello");
        assertFalse(sb.contains('z'));
    }

    @Test
    public void testContains_EmptyString() {
        StrBuilder sb = new StrBuilder("");
        assertFalse(sb.contains('a'));
    }

    @Test
    public void testContains_NullString() {
        StrBuilder sb = new StrBuilder(null);
        assertFalse(sb.contains('a'));
    }
}
