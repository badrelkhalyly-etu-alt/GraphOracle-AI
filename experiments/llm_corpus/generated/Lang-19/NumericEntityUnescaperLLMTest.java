package org.apache.commons.lang3.text.translate;
import static org.junit.Assert.*;
import org.junit.Test;
public class NumericEntityUnescaperLLMTest {
    private final NumericEntityUnescaper u = new NumericEntityUnescaper();
    @Test public void decimalEntity() { assertEquals("A", u.translate("&#65;")); }
    @Test public void hexEntity() { assertEquals("A", u.translate("&#x41;")); }
    @Test public void textAroundEntity() { assertEquals("xAy", u.translate("x&#65;y")); }
    @Test public void supplementaryCodePoint() { assertEquals(new String(Character.toChars(0x1F600)), u.translate("&#x1F600;")); }
    @Test public void missingSemicolonAtEnd() { assertEquals("Test A", u.translate("Test &#65")); }
    @Test public void noEntity() { assertEquals("plain", u.translate("plain")); }
}
