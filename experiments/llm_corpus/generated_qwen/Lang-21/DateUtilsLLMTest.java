package org.apache.commons.lang3.time;

import java.util.Calendar;
import java.util.TimeZone;
import junit.framework.TestCase;

public class DateUtilsLLMTest extends TestCase {

    private Calendar createCalendar(int year, int month, int day, int hour, int minute, int second, int millisecond) {
        Calendar calendar = Calendar.getInstance();
        calendar.set(year, month - 1, day, hour, minute, second);
        calendar.set(Calendar.MILLISECOND, millisecond);
        return calendar;
    }

    public void testIsSameLocalTime_BothNull() {
        try {
            DateUtils.isSameLocalTime(null, null);
            fail("Expected IllegalArgumentException");
        } catch (IllegalArgumentException e) {
            assertEquals("The date must not be null", e.getMessage());
        }
    }

    public void testIsSameLocalTime_FirstNull() {
        try {
            DateUtils.isSameLocalTime(null, createCalendar(2023, 10, 5, 12, 30, 45, 678));
            fail("Expected IllegalArgumentException");
        } catch (IllegalArgumentException e) {
            assertEquals("The date must not be null", e.getMessage());
        }
    }

    public void testIsSameLocalTime_SecondNull() {
        try {
            DateUtils.isSameLocalTime(createCalendar(2023, 10, 5, 12, 30, 45, 678), null);
            fail("Expected IllegalArgumentException");
        } catch (IllegalArgumentException e) {
            assertEquals("The date must not be null", e.getMessage());
        }
    }

    public void testIsSameLocalTime_DifferentClass() {
        Calendar cal1 = createCalendar(2023, 10, 5, 12, 30, 45, 678);
        Calendar cal2 = Calendar.getInstance(TimeZone.getTimeZone("UTC"));
        cal2.setTimeInMillis(cal1.getTimeInMillis());

        assertFalse(DateUtils.isSameLocalTime(cal1, cal2));
    }

    public void testIsSameLocalTime_SameTimeDifferentTimeZone() {
        Calendar cal1 = createCalendar(2023, 10, 5, 12, 30, 45, 678);
        Calendar cal2 = Calendar.getInstance(TimeZone.getTimeZone("America/New_York"));
        cal2.setTimeInMillis(cal1.getTimeInMillis());

        assertTrue(DateUtils.isSameLocalTime(cal1, cal2));
    }

    public void testIsSameLocalTime_DifferentTime() {
        Calendar cal1 = createCalendar(2023, 10, 5, 12, 30, 45, 678);
        Calendar cal2 = createCalendar(2023, 10, 5, 13, 30, 45, 678);

        assertFalse(DateUtils.isSameLocalTime(cal1, cal2));
    }

    public void testIsSameLocalTime_SameTimeSameTimeZone() {
        Calendar cal1 = createCalendar(2023, 10, 5, 12, 30, 45, 678);
        Calendar cal2 = createCalendar(2023, 10, 5, 12, 30, 45, 678);

        assertTrue(DateUtils.isSameLocalTime(cal1, cal2));
    }
}
