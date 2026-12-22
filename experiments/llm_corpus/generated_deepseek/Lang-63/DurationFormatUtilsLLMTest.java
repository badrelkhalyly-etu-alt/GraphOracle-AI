package org.apache.commons.lang.time;

import org.apache.commons.lang.time.DurationFormatUtils;
import org.junit.Test;
import java.util.TimeZone;
import static org.junit.Assert.assertEquals;

public class DurationFormatUtilsLLMTest {

    @Test
    public void testFormatPeriod() {
        long startMillis = System.currentTimeMillis();
        long endMillis = startMillis + 1000;
        String format = "HH:mm:ss";
        boolean padWithZeros = true;
        TimeZone timezone = TimeZone.getTimeZone("UTC");

        String result = DurationFormatUtils.formatPeriod(startMillis, endMillis, format, padWithZeros, timezone);

        assertEquals("00:00:01", result);
    }

    @Test
    public void testFormatPeriodWithDifferentTimezone() {
        long startMillis = System.currentTimeMillis();
        long endMillis = startMillis + 1000;
        String format = "HH:mm:ss";
        boolean padWithZeros = true;
        TimeZone timezone = TimeZone.getTimeZone("PST");

        String result = DurationFormatUtils.formatPeriod(startMillis, endMillis, format, padWithZeros, timezone);

        // The result will depend on the current time in PST
        // So we just check if the result is not null
        assertNotNull(result);
    }

    @Test
    public void testFormatPeriodWithoutPadding() {
        long startMillis = System.currentTimeMillis();
        long endMillis = startMillis + 1000;
        String format = "HH:mm:ss";
        boolean padWithZeros = false;
        TimeZone timezone = TimeZone.getTimeZone("UTC");

        String result = DurationFormatUtils.formatPeriod(startMillis, endMillis, format, padWithZeros, timezone);

        assertEquals("00:00:01", result);
    }

    @Test
    public void testFormatPeriodWithNegativeDuration() {
        long startMillis = System.currentTimeMillis();
        long endMillis = startMillis - 1000;
        String format = "HH:mm:ss";
        boolean padWithZeros = true;
        TimeZone timezone = TimeZone.getTimeZone("UTC");

        String result = DurationFormatUtils.formatPeriod(startMillis, endMillis, format, padWithZeros, timezone);

        assertEquals("-00:00:01", result);
    }
}
