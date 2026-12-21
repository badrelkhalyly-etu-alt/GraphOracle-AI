package org.apache.commons.lang;
import static org.junit.Assert.*;
import org.junit.Test;
public class BooleanUtilsToBooleanLLMTest {
    @Test public void nullIsFalse() { assertFalse(BooleanUtils.toBoolean((String) null)); }
    @Test public void trueLower() { assertTrue(BooleanUtils.toBoolean("true")); }
    @Test public void trueMixed() { assertTrue(BooleanUtils.toBoolean("tRUe")); }
    @Test public void onAndYes() { assertTrue(BooleanUtils.toBoolean("on") && BooleanUtils.toBoolean("YES")); }
    @Test public void falseString() { assertFalse(BooleanUtils.toBoolean("false")); }
    @Test public void threeLetterNonYes() { assertFalse(BooleanUtils.toBoolean("tru")); }
    @Test public void garbage() { assertFalse(BooleanUtils.toBoolean("x gti")); }
}
