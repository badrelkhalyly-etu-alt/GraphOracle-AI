package org.apache.commons.lang3.time;
import static org.junit.Assert.*;
import java.util.Calendar;
import java.util.GregorianCalendar;
import org.junit.Test;
public class DateUtilsSameLocalTimeLLMTest {
    private static Calendar cal(int y, int m, int d, int h, int min) {
        Calendar c = new GregorianCalendar(y, m, d, h, min, 0); c.set(Calendar.MILLISECOND, 0); return c;
    }
    @Test public void identicalFields() { assertTrue(DateUtils.isSameLocalTime(cal(2010, 0, 1, 10, 30), cal(2010, 0, 1, 10, 30))); }
    @Test public void differentMinute() { assertFalse(DateUtils.isSameLocalTime(cal(2010, 0, 1, 10, 30), cal(2010, 0, 1, 10, 31))); }
    @Test public void morningVersusEvening() { assertFalse(DateUtils.isSameLocalTime(cal(2010, 0, 1, 4, 0), cal(2010, 0, 1, 16, 0))); }
    @Test public void differentYear() { assertFalse(DateUtils.isSameLocalTime(cal(2010, 0, 1, 10, 0), cal(2011, 0, 1, 10, 0))); }
}
