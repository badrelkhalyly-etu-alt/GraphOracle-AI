package org.apache.commons.lang.time;

import java.util.Calendar;
import java.util.Date;
import java.util.TimeZone;
import junit.framework.TestCase;

public class DurationFormatUtilsLLMTest extends TestCase {

    private static final long ONE_SECOND = 1000L;
    private static final long ONE_MINUTE = 60 * ONE_SECOND;
    private static final long ONE_HOUR = 60 * ONE_MINUTE;
    private static final long ONE_DAY = 24 * ONE_HOUR;
    private static final long ONE_MONTH = 30 * ONE_DAY;
    private static final long ONE_YEAR = 365 * ONE_DAY;

    public void testFormatPeriod() {
        TimeZone utcTimeZone = TimeZone.getTimeZone("UTC");

        // Test basic period formatting
        assertEquals("00:00:01", DurationFormatUtils.formatPeriod(0, ONE_SECOND, "HH:mm:ss", false, utcTimeZone));
        assertEquals("00:01:00", DurationFormatUtils.formatPeriod(0, ONE_MINUTE, "HH:mm:ss", false, utcTimeZone));
        assertEquals("01:00:00", DurationFormatUtils.formatPeriod(0, ONE_HOUR, "HH:mm:ss", false, utcTimeZone));
        assertEquals("01:00:00", DurationFormatUtils.formatPeriod(0, ONE_DAY, "HH:mm:ss", false, utcTimeZone));
        assertEquals("01:00:00", DurationFormatUtils.formatPeriod(0, ONE_MONTH, "HH:mm:ss", false, utcTimeZone));
        assertEquals("01:00:00", DurationFormatUtils.formatPeriod(0, ONE_YEAR, "HH:mm:ss", false, utcTimeZone));

        // Test padding with zeros
        assertEquals("00:00:01", DurationFormatUtils.formatPeriod(0, ONE_SECOND, "HH:mm:ss", true, utcTimeZone));
        assertEquals("00:01:00", DurationFormatUtils.formatPeriod(0, ONE_MINUTE, "HH:mm:ss", true, utcTimeZone));
        assertEquals("01:00:00", DurationFormatUtils.formatPeriod(0, ONE_HOUR, "HH:mm:ss", true, utcTimeZone));
        assertEquals("01:00:00", DurationFormatUtils.formatPeriod(0, ONE_DAY, "HH:mm:ss", true, utcTimeZone));
        assertEquals("01:00:00", DurationFormatUtils.formatPeriod(0, ONE_MONTH, "HH:mm:ss", true, utcTimeZone));
        assertEquals("01:00:00", DurationFormatUtils.formatPeriod(0, ONE_YEAR, "HH:mm:ss", true, utcTimeZone));

        // Test different formats
        assertEquals("1 day", DurationFormatUtils.formatPeriod(0, ONE_DAY, "d 'day'", false, utcTimeZone));
        assertEquals("1 day", DurationFormatUtils.formatPeriod(0, ONE_DAY, "d 'day'", true, utcTimeZone));
        assertEquals("1 hour", DurationFormatUtils.formatPeriod(0, ONE_HOUR, "H 'hour'", false, utcTimeZone));
        assertEquals("1 hour", DurationFormatUtils.formatPeriod(0, ONE_HOUR, "H 'hour'", true, utcTimeZone));
        assertEquals("1 minute", DurationFormatUtils.formatPeriod(0, ONE_MINUTE, "m 'minute'", false, utcTimeZone));
        assertEquals("1 minute", DurationFormatUtils.formatPeriod(0, ONE_MINUTE, "m 'minute'", true, utcTimeZone));
        assertEquals("1 second", DurationFormatUtils.formatPeriod(0, ONE_SECOND, "s 'second'", false, utcTimeZone));
        assertEquals("1 second", DurationFormatUtils.formatPeriod(0, ONE_SECOND, "s 'second'", true, utcTimeZone));

        // Test mixed units
        assertEquals("1 day 1 hour", DurationFormatUtils.formatPeriod(0, ONE_DAY + ONE_HOUR, "d 'day' H 'hour'", false, utcTimeZone));
        assertEquals("1 day 1 hour", DurationFormatUtils.formatPeriod(0, ONE_DAY + ONE_HOUR, "d 'day' H 'hour'", true, utcTimeZone));
        assertEquals("1 day 1 hour 1 minute", DurationFormatUtils.formatPeriod(0, ONE_DAY + ONE_HOUR + ONE_MINUTE, "d 'day' H 'hour' m 'minute'", false, utcTimeZone));
        assertEquals("1 day 1 hour 1 minute", DurationFormatUtils.formatPeriod(0, ONE_DAY + ONE_HOUR + ONE_MINUTE, "d 'day' H 'hour' m 'minute'", true, utcTimeZone));
        assertEquals("1 day 1 hour 1 minute 1 second", DurationFormatUtils.formatPeriod(0, ONE_DAY + ONE_HOUR + ONE_MINUTE + ONE_SECOND, "d 'day' H 'hour' m 'minute' s 'second'", false, utcTimeZone));
        assertEquals("1 day 1 hour 1 minute 1 second", DurationFormatUtils.formatPeriod(0, ONE_DAY + ONE_HOUR + ONE_MINUTE + ONE_SECOND, "d 'day' H 'hour' m 'minute' s 'second'", true, utcTimeZone));

        // Test negative periods
        assertEquals("-00:00:01", DurationFormatUtils.formatPeriod(ONE_SECOND, 0, "HH:mm:ss", false, utcTimeZone));
        assertEquals("-00:01:00", DurationFormatUtils.formatPeriod(ONE_MINUTE, 0, "HH:mm:ss", false, utcTimeZone));
        assertEquals("-01:00:00", DurationFormatUtils.formatPeriod(ONE_HOUR, 0, "HH:mm:ss", false, utcTimeZone));
        assertEquals("-01:00:00", DurationFormatUtils.formatPeriod(ONE_DAY, 0, "HH:mm:ss", false, utcTimeZone));
        assertEquals("-01:00:00", DurationFormatUtils.formatPeriod(ONE_MONTH, 0, "HH:mm:ss", false, utcTimeZone));
        assertEquals("-01:00:00", DurationFormatUtils.formatPeriod(ONE_YEAR, 0, "HH:mm:ss", false, utcTimeZone));

        // Test different timezones
        TimeZone pstTimeZone = TimeZone.getTimeZone("PST");
        assertEquals("07:00:00", DurationFormatUtils.formatPeriod(0, ONE_DAY, "HH:mm:ss", false, pstTimeZone));
        assertEquals("07:00:00", DurationFormatUtils.formatPeriod(0, ONE_DAY, "HH:mm:ss", true, pstTimeZone));
    }
}
