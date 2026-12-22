package org.apache.commons.lang3;

import org.junit.Test;
import static org.junit.Assert.*;

public class StringUtilsLLMTest {

    @Test
    public void testJoinWithNullArray() {
        String result = StringUtils.join(null, ';', 0, 0);
        assertNull(result);
    }

    @Test
    public void testJoinWithEmptyArray() {
        String result = StringUtils.join(new Object[0], ';', 0, 0);
        assertEquals("", result);
    }

    @Test
    public void testJoinWithNullElementsInArray() {
        String result = StringUtils.join(new Object[] {null, null}, ';', 0, 2);
        assertEquals(";", result);
    }

    @Test
    public void testJoinWithEmptyStringsInArray() {
        String result = StringUtils.join(new Object[] {"", ""}, ';', 0, 2);
        assertEquals(";", result);
    }

    @Test
    public void testJoinWithNormalArray() {
        String result = StringUtils.join(new Object[] {"a", "b", "c"}, ';', 0, 3);
        assertEquals("a;b;c", result);
    }

    @Test
    public void testJoinWithStartAndEndIndex() {
        String result = StringUtils.join(new Object[] {"a", "b", "c"}, ';', 1, 2);
        assertEquals("b", result);
    }
}
