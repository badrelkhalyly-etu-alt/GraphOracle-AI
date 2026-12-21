package org.apache.commons.lang3.text.translate;
import static org.junit.Assert.*;
import java.io.StringWriter;
import org.junit.Test;
import org.apache.commons.lang3.StringEscapeUtils;
public class CharSequenceTranslatorLLMTest {
    @Test public void nullInputWritesNothing() throws Exception {
        StringWriter w = new StringWriter();
        StringEscapeUtils.ESCAPE_JAVA.translate(null, w);
        assertEquals("", w.toString());
    }
    @Test public void plainAsciiUnchanged() throws Exception {
        StringWriter w = new StringWriter();
        StringEscapeUtils.ESCAPE_JAVA.translate("abc", w);
        assertEquals("abc", w.toString());
    }
    @Test public void quotesEscaped() { assertEquals("say \\\"hi\\\"", StringEscapeUtils.ESCAPE_JAVA.translate("say \"hi\"")); }
    @Test public void csvKeepsSurrogatePair() { assertEquals("\uD842\uDFB7A", StringEscapeUtils.escapeCsv("\uD842\uDFB7A")); }
    @Test public void csvQuotesComma() { assertEquals("\"a,b\"", StringEscapeUtils.escapeCsv("a,b")); }
}
