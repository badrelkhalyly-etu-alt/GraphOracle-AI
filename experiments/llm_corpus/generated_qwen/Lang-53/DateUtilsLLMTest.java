package org.apache.commons.lang.time;

import java.util.Calendar;
import java.util.Date;

import junit.framework.TestCase;

public class DateUtilsLLMTest extends TestCase {

    public void testModifyMillisecondsTruncate() {
        Calendar cal = Calendar.getInstance();
        cal.setTime(new Date(0)); // January 1, 1970, 00:00:00 GMT
        cal.set(Calendar.MILLISECOND, 123);

        DateUtils.modify(cal, Calendar.MILLISECOND, false);

        assertEquals(0, cal.get(Calendar.MILLISECOND));
    }

    public void testModifyMillisecondsRound() {
        Calendar cal = Calendar.getInstance();
        cal.setTime(new Date(0)); // January 1, 1970, 00:00:00 GMT
        cal.set(Calendar.MILLISECOND, 567);

        DateUtils.modify(cal, Calendar.MILLISECOND, true);

        assertEquals(1000, cal.get(Calendar.MILLISECOND));
    }

    public void testModifySecondsTruncate() {
        Calendar cal = Calendar.getInstance();
        cal.setTime(new Date(0)); // January 1, 1970, 00:00:00 GMT
        cal.set(Calendar.SECOND, 12);

        DateUtils.modify(cal, Calendar.SECOND, false);

        assertEquals(0, cal.get(Calendar.SECOND));
    }

    public void testModifySecondsRound() {
        Calendar cal = Calendar.getInstance();
        cal.setTime(new Date(0)); // January 1, 1970, 00:00:00 GMT
        cal.set(Calendar.SECOND, 37);

        DateUtils.modify(cal, Calendar.SECOND, true);

        assertEquals(60, cal.get(Calendar.SECOND));
    }

    public void testModifyMinutesTruncate() {
        Calendar cal = Calendar.getInstance();
        cal.setTime(new Date(0)); // January 1, 1970, 00:00:00 GMT
        cal.set(Calendar.MINUTE, 12);

        DateUtils.modify(cal, Calendar.MINUTE, false);

        assertEquals(0, cal.get(Calendar.MINUTE));
    }

    public void testModifyMinutesRound() {
        Calendar cal = Calendar.getInstance();
        cal.setTime(new Date(0)); // January 1, 1970, 00:00:00 GMT
        cal.set(Calendar.MINUTE, 37);

        DateUtils.modify(cal, Calendar.MINUTE, true);

        assertEquals(60, cal.get(Calendar.MINUTE));
    }

    public void testModifyYearLargeValueThrowsException() {
        Calendar cal = Calendar.getInstance();
        cal.set(Calendar.YEAR, 280000001);

        try {
            DateUtils.modify(cal, Calendar.DAY_OF_YEAR, false);
            fail("Expected ArithmeticException");
        } catch (ArithmeticException e) {
            // Expected exception
        }
    }

    public void testModifyUnsupportedFieldThrowsException() {
        Calendar cal = Calendar.getInstance();

        try {
            DateUtils.modify(cal, 999, false);
            fail("Expected IllegalArgumentException");
        } catch (IllegalArgumentException e) {
            // Expected exception
        }
    }
}
