package org.apache.commons.lang.time;

import java.util.Calendar;

import org.junit.Test;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertTrue;
import static org.junit.Assert.fail;

public class DateUtilsLLMTest {

    @Test
    public void testModify() {
        Calendar cal = Calendar.getInstance();
        cal.set(2018, 11, 30, 12, 0, 0);
        try {
            DateUtils.modify(cal, Calendar.DATE, true);
            fail("Expected ArithmeticException");
        } catch (ArithmeticException e) {
            // Expected
        }
        cal.set(2018, 11, 30, 12, 0, 0);
        DateUtils.modify(cal, Calendar.DATE, false);
        assertEquals(30, cal.get(Calendar.DATE));
        cal.set(2018, 11, 30, 12, 0, 0);
        DateUtils.modify(cal, Calendar.HOUR_OF_DAY, true);
        assertTrue(cal.get(Calendar.HOUR_OF_DAY) >= 13);
        cal.set(2018, 11, 30, 12, 0, 0);
        DateUtils.modify(cal, Calendar.HOUR_OF_DAY, false);
        assertTrue(cal.get(Calendar.HOUR_OF_DAY) <= 11);
    }
}
