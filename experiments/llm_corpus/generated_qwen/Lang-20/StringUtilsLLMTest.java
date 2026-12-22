package org.apache.commons.lang3;

import org.junit.BeforeClass;
import org.junit.Test;

import static org.junit.Assert.*;

public class StringUtilsLLMTest {

    private static final String EMPTY = "";

    @BeforeClass
    public static void setUp() {
        // No setup needed for this test class
    }

    @Test
    public void testJoinWithNullArray() {
        assertNull("Should return null when the array is null", StringUtils.join(null, ','));
    }

    @Test
    public void testJoinWithEmptyArray() {
        assertEquals("Should return an empty string when the array is empty", EMPTY, StringUtils.join(new Object[]{}, ','));
    }

    @Test
    public void testJoinWithNullElementInArray() {
        assertEquals("Should handle null elements in the array", ";;", StringUtils.join(new Object[]{null, ""}, ';'));
    }

    @Test
    public void testJoinWithNonEmptyArrayAndSeparator() {
        assertEquals("Should join non-empty array elements with the specified separator", "a,b,c", StringUtils.join(new Object[]{"a", "b", "c"}, ','));
    }

    @Test
    public void testJoinWithNullSeparator() {
        assertEquals("Should join without a separator when it is null", "abc", StringUtils.join(new Object[]{"a", "b", "c"}, null));
    }

    @Test
    public void testJoinWithStartIndexAndEndIndex() {
        assertEquals("Should join elements from startIndex to endIndex", "b;c", StringUtils.join(new Object[]{"a", "b", "c"}, ',', 1, 3));
    }

    @Test(expected = IndexOutOfBoundsException.class)
    public void testJoinWithInvalidStartIndex() {
        StringUtils.join(new Object[]{"a", "b", "c"}, ',', -1, 3);
    }

    @Test(expected = IndexOutOfBoundsException.class)
    public void testJoinWithInvalidEndIndex() {
        StringUtils.join(new Object[]{"a", "b", "c"}, ',', 1, 5);
    }
}
