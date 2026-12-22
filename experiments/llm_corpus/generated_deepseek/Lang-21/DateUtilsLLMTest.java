package org.apache.commons.lang3.time;

import org.junit.Test;
import static org.junit.Assert.*;
import java.util.Calendar;
import java.util.GregorianCalendar;

public class DateUtilsLLMTest {

    @Test(expected = IllegalArgumentException.class)
    public void testNullCalendar() {
        Calendar cal1 = null;
        Calendar cal2 = new GregorianCalendar();
        DateUtils.isSameLocalTime(cal1, cal2);
    }

    @Test
    public void testSameCalendar() {
        Calendar cal1 = new GregorianCalendar(2022, Calendar.JANUARY, 1, 10, 30, 0);
        Calendar cal2 = new GregorianCalendar(2022, Calendar.JANUARY, 1, 10, 30, 0);
        assertTrue(DateUtils.isSameLocalTime(cal1, cal2));
    }

    @Test
    public void testDifferentCalendar() {
        Calendar cal1 = new GregorianCalendar(2022, Calendar.JANUARY, 1, 10, 30, 0);
        Calendar cal2 = new GregorianCalendar(2022, Calendar.JANUARY, 1, 11, 30, 0);
        assertFalse(DateUtils.isSameLocalTime(cal1, cal2));
    }

    @Test
    public void testDifferentClass() {
        Calendar cal1 = new GregorianCalendar(2022, Calendar.JANUARY, 1, 10, 30, 0);
        Calendar cal2 = Calendar.getInstance();
        cal2.setTime(cal1.getTime());
        assertFalse(DateUtils.isSameLocalTime(cal1, cal2));
    }
}
