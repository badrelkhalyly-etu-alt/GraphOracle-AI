package org.apache.commons.lang3.time;
import static org.junit.Assert.*;
import java.util.Date;
import java.util.Locale;
import java.util.TimeZone;
import org.junit.Test;
public class FastDateFormatLLMTest {
    private static final TimeZone UTC = TimeZone.getTimeZone("UTC");
    @Test public void epochIsoDate() { assertEquals("1970-01-01", FastDateFormat.getInstance("yyyy-MM-dd", UTC).format(new Date(0L))); }
    @Test public void timeOfDay() { assertEquals("01:00", FastDateFormat.getInstance("HH:mm", UTC).format(new Date(3600000L))); }
    @Test public void monthName() { assertEquals("January", FastDateFormat.getInstance("MMMM", UTC, Locale.ENGLISH).format(new Date(0L))); }
    @Test public void germanWeekOfYear() {
        // 1 January 2010 belongs to ISO week 53 of 2009 in Germany
        Date d = new Date(1262304000000L);
        assertEquals("53", FastDateFormat.getInstance("ww", UTC, Locale.GERMANY).format(d));
    }
}
