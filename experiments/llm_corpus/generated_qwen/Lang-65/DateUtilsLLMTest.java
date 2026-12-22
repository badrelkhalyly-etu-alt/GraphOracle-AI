package org.apache.commons.lang.time;

import java.util.Calendar;
import java.util.GregorianCalendar;
import junit.framework.TestCase;

public class DateUtilsLLMTest extends TestCase {

    public void testModify_Round() {
        Calendar cal = new GregorianCalendar(2023, Calendar.JANUARY, 15, 12, 30, 45);
        DateUtils.modify(cal, Calendar.DAY_OF_MONTH, true);
        assertEquals(16, cal.get(Calendar.DAY_OF_MONTH));
        
        cal = new GregorianCalendar(2023, Calendar.JANUARY, 16, 12, 30, 45);
        DateUtils.modify(cal, Calendar.DAY_OF_MONTH, true);
        assertEquals(16, cal.get(Calendar.DAY_OF_MONTH));
        
        cal = new GregorianCalendar(2023, Calendar.JANUARY, 15, 12, 30, 45);
        DateUtils.modify(cal, Calendar.MONTH, true);
        assertEquals(2, cal.get(Calendar.MONTH));
        
        cal = new GregorianCalendar(2023, Calendar.DECEMBER, 15, 12, 30, 45);
        DateUtils.modify(cal, Calendar.MONTH, true);
        assertEquals(1, cal.get(Calendar.MONTH));
        
        cal = new GregorianCalendar(2023, Calendar.JANUARY, 15, 12, 30, 45);
        DateUtils.modify(cal, Calendar.YEAR, true);
        assertEquals(2024, cal.get(Calendar.YEAR));
        
        cal = new GregorianCalendar(2023, Calendar.DECEMBER, 31, 12, 30, 45);
        DateUtils.modify(cal, Calendar.YEAR, true);
        assertEquals(2024, cal.get(Calendar.YEAR));
    }

    public void testModify_Truncate() {
        Calendar cal = new GregorianCalendar(2023, Calendar.JANUARY, 15, 12, 30, 45);
        DateUtils.modify(cal, Calendar.DAY_OF_MONTH, false);
        assertEquals(15, cal.get(Calendar.DAY_OF_MONTH));
        
        cal = new GregorianCalendar(2023, Calendar.JANUARY, 16, 12, 30, 45);
        DateUtils.modify(cal, Calendar.DAY_OF_MONTH, false);
        assertEquals(16, cal.get(Calendar.DAY_OF_MONTH));
        
        cal = new GregorianCalendar(2023, Calendar.JANUARY, 15, 12, 30, 45);
        DateUtils.modify(cal, Calendar.MONTH, false);
        assertEquals(1, cal.get(Calendar.MONTH));
        
        cal = new GregorianCalendar(2023, Calendar.DECEMBER, 15, 12, 30, 45);
        DateUtils.modify(cal, Calendar.MONTH, false);
        assertEquals(12, cal.get(Calendar.MONTH));
        
        cal = new GregorianCalendar(2023, Calendar.JANUARY, 15, 12, 30, 45);
        DateUtils.modify(cal, Calendar.YEAR, false);
        assertEquals(2023, cal.get(Calendar.YEAR));
        
        cal = new GregorianCalendar(2023, Calendar.DECEMBER, 31, 12, 30, 45);
        DateUtils.modify(cal, Calendar.YEAR, false);
        assertEquals(2023, cal.get(Calendar.YEAR));
    }

    public void testModify_SemiMonth() {
        Calendar cal = new GregorianCalendar(2023, Calendar.JANUARY, 1, 12, 30, 45);
        DateUtils.modify(cal, DateUtils.SEMI_MONTH, true);
        assertEquals(16, cal.get(Calendar.DAY_OF_MONTH));
        
        cal = new GregorianCalendar(2023, Calendar.JANUARY, 16, 12, 30, 45);
        DateUtils.modify(cal, DateUtils.SEMI_MONTH, true);
        assertEquals(16, cal.get(Calendar.DAY_OF_MONTH));
        
        cal = new GregorianCalendar(2023, Calendar.JANUARY, 1, 12, 30, 45);
        DateUtils.modify(cal, DateUtils.SEMI_MONTH, false);
        assertEquals(1, cal.get(Calendar.DAY_OF_MONTH));
        
        cal = new GregorianCalendar(2023, Calendar.JANUARY, 16, 12, 30, 45);
        DateUtils.modify(cal, DateUtils.SEMI_MONTH, false);
        assertEquals(16, cal.get(Calendar.DAY_OF_MONTH));
    }

    public void testModify_AmPm() {
        Calendar cal = new GregorianCalendar(2023, Calendar.JANUARY, 1, 13, 30, 45);
        DateUtils.modify(cal, Calendar.AM_PM, true);
        assertEquals(1, cal.get(Calendar.AM_PM));
        
        cal = new GregorianCalendar(2023, Calendar.JANUARY, 1, 12, 30, 45);
        DateUtils.modify(cal, Calendar.AM_PM, true);
        assertEquals(1, cal.get(Calendar.AM_PM));
        
        cal = new GregorianCalendar(2023, Calendar.JANUARY, 1, 13, 30, 45);
        DateUtils.modify(cal, Calendar.AM_PM, false);
        assertEquals(1, cal.get(Calendar.AM_PM));
        
        cal = new GregorianCalendar(2023, Calendar.JANUARY, 1, 12, 30, 45);
        DateUtils.modify(cal, Calendar.AM_PM, false);
        assertEquals(0, cal.get(Calendar.AM_PM));
    }

    public void testModify_YearTooLarge() {
        try {
            Calendar cal = new GregorianCalendar(280000001, Calendar.JANUARY, 1, 12, 30, 45);
            DateUtils.modify(cal, Calendar.DAY_OF_MONTH, true);
            fail("Expected ArithmeticException");
        } catch (ArithmeticException e) {
            // Expected
        }
    }
}
