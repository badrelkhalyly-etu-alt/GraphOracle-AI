package org.apache.commons.lang.text;
import static org.junit.Assert.*;
import org.junit.Test;
public class StrBuilderContainsLLMTest {
    @Test public void containsPresent() { assertTrue(new StrBuilder("abc").contains('b')); }
    @Test public void containsAbsent() { assertFalse(new StrBuilder("abc").contains('z')); }
    @Test public void emptyBuilder() { assertFalse(new StrBuilder().contains('a')); }
    @Test public void truncatedContentIsNotFound() {
        StrBuilder sb = new StrBuilder("abcdef");
        sb.setLength(2);
        assertFalse(sb.contains('e'));
    }
}
