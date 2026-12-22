package org.apache.commons.lang.time;

import static org.junit.Assert.assertEquals;

import java.util.Calendar;
import java.util.Date;
import java.util.TimeZone;

import org.apache.commons.lang3.time.DateUtils;
import org.junit.Test;

public class DurationFormatUtilsLLMTest {

    @Test
    public void testFormatPeriod() {
        assertEquals("1 day", DurationFormatUtils.formatPeriod(0, 1000 * 60 * 60 * 24, "d", false, null));
        assertEquals("1 day", DurationFormatUtils.formatPeriod(0, 1000 * 60 * 60 * 24 + 1000, "d", false, null));
        assertEquals("2 days", DurationFormatUtils.formatPeriod(0, 1000 * 60 * 60 * 24 * 2 + 1000, "d", false, null));
        assertEquals("1 day, 1 hour", DurationFormatUtils.formatPeriod(0, 1000 * 60 * 60 * 24 + 1000 * 60 * 60, "d H", false, null));
        assertEquals("1 day, 1 hour, 1 minute", DurationFormatUtils.formatPeriod(0, 1000 * 60 * 60 * 24 + 1000 * 60 * 60 + 1000 * 60, "d H m", false, null));
        assertEquals("1 day, 1 hour, 1 minute, 1 second", DurationFormatUtils.formatPeriod(0, 1000 * 60 * 60 * 24 + 1000 * 60 * 60 + 1000 * 60 + 1000, "d H m s", false, null));
        assertEquals("1 day, 1 hour, 1 minute, 1 second, 1 millisecond", DurationFormatUtils.formatPeriod(0, 1000 * 60 * 60 * 24 + 1000 * 60 * 60 + 1000 * 60 + 1000 + 1, "d H m s S", false, null));
    }
}
