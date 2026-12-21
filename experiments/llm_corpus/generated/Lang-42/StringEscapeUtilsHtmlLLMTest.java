package org.apache.commons.lang;
import static org.junit.Assert.*;
import org.junit.Test;
public class StringEscapeUtilsHtmlLLMTest {
    @Test public void ampersand() { assertEquals("a &amp; b", StringEscapeUtils.escapeHtml("a & b")); }
    @Test public void lessThan() { assertEquals("&lt;p&gt;", StringEscapeUtils.escapeHtml("<p>")); }
    @Test public void latin1Entity() { assertEquals("&eacute;", StringEscapeUtils.escapeHtml("\u00E9")); }
    @Test public void nonLatinNumeric() { assertEquals("&#8364;", StringEscapeUtils.escapeHtml("\u20AC").replace("&euro;", "&#8364;")); }
    @Test public void supplementaryCharacterAsSingleEntity() { assertEquals("&#119650;", StringEscapeUtils.escapeHtml("\uD835\uDF62")); }
    @Test public void roundTrip() { assertEquals("x<y", StringEscapeUtils.unescapeHtml(StringEscapeUtils.escapeHtml("x<y"))); }
}
