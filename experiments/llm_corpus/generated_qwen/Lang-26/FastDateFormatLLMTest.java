package org.apache.commons.lang3.time;

import java.util.Calendar;
import java.util.Date;
import java.util.GregorianCalendar;
import java.util.TimeZone;
import junit.framework.TestCase;

public class FastDateFormatLLMTest extends TestCase {

    private static final TimeZone UTC_TIME_ZONE = TimeZone.getTimeZone("UTC");

    public void testFormatWithValidDate() {
        Date now = new Date();
        FastDateFormat formatter = FastDateFormat.getInstance("yyyy-MM-dd HH:mm:ss", UTC_TIME_ZONE);
        String formattedDate = formatter.format(now);
        assertNotNull(formattedDate);
        assertTrue(formattedDate.length() > 0);
    }

    public void testFormatWithNullDate() {
        FastDateFormat formatter = FastDateFormat.getInstance("yyyy-MM-dd HH:mm:ss", UTC_TIME_ZONE);
        String formattedDate = formatter.format(null);
        assertNull(formattedDate);
    }

    public void testFormatWithDifferentTimeZone() {
        Date now = new Date();
        FastDateFormat formatter = FastDateFormat.getInstance("yyyy-MM-dd HH:mm:ss", TimeZone.getTimeZone("America/New_York"));
        String formattedDateNewYork = formatter.format(now);

        formatter.setTimeZone(UTC_TIME_ZONE);
        String formattedDateUTC = formatter.format(now);

        assertFalse(formattedDateNewYork.equals(formattedDateUTC));
    }

    public void testFormatWithEmptyPattern() {
        Date now = new Date();
        FastDateFormat formatter = FastDateFormat.getInstance("", UTC_TIME_ZONE);
        String formattedDate = formatter.format(now);
        assertEquals("", formattedDate);
    }

    public void testFormatWithInvalidPattern() {
        Date now = new Date();
        FastDateFormat formatter = FastDateFormat.getInstance("invalidPattern", UTC_TIME_ZONE);
        try {
            formatter.format(now);
            fail("Expected IllegalArgumentException for invalid pattern");
        } catch (IllegalArgumentException e) {
            // Expected exception
        }
    }
}
