package org.apache.commons.lang.time;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertTrue;
import static org.junit.Assert.fail;

import java.util.Calendar;
import java.util.Date;

import org.junit.Test;

public class DateUtilsLLMTest {

    @Test
    public void testModify() {
        Calendar val = Calendar.getInstance();
        val.set(2010, 0, 1, 0, 0, 0);
        val.set(Calendar.MILLISECOND, 0);
        assertEquals(0, val.get(Calendar.MILLISECOND));
        DateUtils.modify(val, DateUtils.MILLIS_PER_DAY, true);
        assertEquals(0, val.get(Calendar.MILLISECOND));
        DateUtils.modify(val, DateUtils.MILLIS_PER_DAY, false);
        assertEquals(86399999, val.get(Calendar.MILLISECOND));
        try {
            DateUtils.modify(val, -999, true);
            fail();
        } catch (ArithmeticException ex) {}
        try {
            DateUtils.modify(val, 999, true);
            fail();
        } catch (ArithmeticException ex) {}
    }

    @Test
    public void testTrucate() {
        Calendar val = Calendar.getInstance();
        val.set(2010, 0, 1, 0, 0, 0);
        val.set(Calendar.MILLISECOND, 0);
        assertEquals(0, val.get(Calendar.MILLISECOND));
        DateUtils.modify(val, DateUtils.MILLIS_PER_DAY, false);
        assertEquals(0, val.get(Calendar.MILLISECOND));
        DateUtils.modify(val, DateUtils.MILLIS_PER_DAY, true);
        assertEquals(86399999, val.get(Calendar.MILLISECOND));
    }

    @Test
    public void testRound() {
        Calendar val = Calendar.getInstance();
        val.set(2010, 0, 1, 0, 0, 0);
        val.set(Calendar.MILLISECOND, 0);
        assertEquals(0, val.get(Calendar.MILLISECOND));
        DateUtils.modify(val, DateUtils.MILLIS_PER_DAY, true);
        assertEquals(0, val.get(Calendar.MILLISECOND));
        DateUtils.modify(val, DateUtils.MILLIS_PER_DAY, false);
        assertEquals(86400000, val.get(Calendar.MILLISECOND));
    }

    @Test
    public void testSemiMonth() {
        Calendar val = Calendar.getInstance();
        val.set(2010, 0, 1, 0, 0, 0);
        val.set(Calendar.MILLISECOND, 0);
        assertEquals(0, val.get(Calendar.MILLISECOND));
        DateUtils.modify(val, DateUtils.SEMI_MONTH, true);
        assertEquals(0, val.get(Calendar.MILLISECOND));
        DateUtils.modify(val, DateUtils.SEMI_MONTH, false);
        assertEquals(43199999, val.get(Calendar.MILLISECOND));
    }

    @Test
    public void testAmPm() {
        Calendar val = Calendar.getInstance();
        val.set(2010, 0, 1, 0, 0, 0);
        val.set(Calendar.MILLISECOND, 0);
        assertEquals(0, val.get(Calendar.MILLISECOND));
        DateUtils.modify(val, Calendar.AM_PM, true);
        assertEquals(0, val.get(Calendar.MILLISECOND));
        DateUtils.modify(val, Calendar.AM_PM, false);
        assertEquals(43199999, val.get(Calendar.MILLISECOND));
    }

}
