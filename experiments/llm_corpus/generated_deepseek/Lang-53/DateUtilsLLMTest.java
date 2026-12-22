package org.apache.commons.lang.time;

import org.junit.Test;
import static org.junit.Assert.*;
import java.util.Calendar;
import java.util.Date;

public class DateUtilsLLMTest {

    @Test
    public void testModify() {
        Calendar calendar = Calendar.getInstance();
        calendar.set(2022, Calendar.JANUARY, 1, 12, 30, 45);
        DateUtils.modify(calendar, Calendar.SECOND, true);
        assertEquals(45, calendar.get(Calendar.SECOND));
        assertEquals(0, calendar.get(Calendar.MILLISECOND));

        calendar.set(2022, Calendar.JANUARY, 1, 12, 30, 45);
        DateUtils.modify(calendar, Calendar.MINUTE, true);
        assertEquals(30, calendar.get(Calendar.MINUTE));
        assertEquals(0, calendar.get(Calendar.SECOND));
        assertEquals(0, calendar.get(Calendar.MILLISECOND));

        calendar.set(2022, Calendar.JANUARY, 1, 12, 30, 45);
        DateUtils.modify(calendar, Calendar.HOUR_OF_DAY, true);
        assertEquals(12, calendar.get(Calendar.HOUR_OF_DAY));
        assertEquals(0, calendar.get(Calendar.MINUTE));
        assertEquals(0, calendar.get(Calendar.SECOND));
        assertEquals(0, calendar.get(Calendar.MILLISECOND));

        calendar.set(2022, Calendar.JANUARY, 1, 12, 30, 45);
        DateUtils.modify(calendar, Calendar.DATE, true);
        assertEquals(1, calendar.get(Calendar.DATE));
        assertEquals(0, calendar.get(Calendar.HOUR_OF_DAY));
        assertEquals(0, calendar.get(Calendar.MINUTE));
        assertEquals(0, calendar.get(Calendar.SECOND));
        assertEquals(0, calendar.get(Calendar.MILLISECOND));

        calendar.set(2022, Calendar.JANUARY, 1, 12, 30, 45);
        DateUtils.modify(calendar, Calendar.MONTH, true);
        assertEquals(0, calendar.get(Calendar.MONTH));
        assertEquals(1, calendar.get(Calendar.YEAR));
        assertEquals(0, calendar.get(Calendar.DATE));
        assertEquals(0, calendar.get(Calendar.HOUR_OF_DAY));
        assertEquals(0, calendar.get(Calendar.MINUTE));
        assertEquals(0, calendar.get(Calendar.SECOND));
        assertEquals(0, calendar.get(Calendar.MILLISECOND));

        calendar.set(2022, Calendar.JANUARY, 1, 12, 30, 45);
        DateUtils.modify(calendar, Calendar.YEAR, true);
        assertEquals(0, calendar.get(Calendar.YEAR));
        assertEquals(0, calendar.get(Calendar.MONTH));
        assertEquals(1, calendar.get(Calendar.DATE));
        assertEquals(0, calendar.get(Calendar.HOUR_OF_DAY));
        assertEquals(0, calendar.get(Calendar.MINUTE));
        assertEquals(0, calendar.get(Calendar.SECOND));
        assertEquals(0, calendar.get(Calendar.MILLISECOND));
    }

    @Test(expected = ArithmeticException.class)
    public void testModifyWithLargeYear() {
        Calendar calendar = Calendar.getInstance();
        calendar.set(280000001, Calendar.JANUARY, 1, 12, 30, 45);
        DateUtils.modify(calendar, Calendar.YEAR, true);
    }

    @Test(expected = IllegalArgumentException.class)
    public void testModifyWithUnsupportedField() {
        Calendar calendar = Calendar.getInstance();
        DateUtils.modify(calendar, 9999, true);
    }
}
