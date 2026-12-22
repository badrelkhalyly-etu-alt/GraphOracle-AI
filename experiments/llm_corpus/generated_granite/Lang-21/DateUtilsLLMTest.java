package org.apache.commons.lang3.time;

import java.util.Calendar;
import org.junit.Test;
import static org.junit.Assert.*;

public class DateUtilsLLMTest {

    @Test
    public void testIsSameLocalTime() {
        Calendar cal1 = Calendar.getInstance();
        Calendar cal2 = Calendar.getInstance();
        assertTrue(DateUtils.isSameLocalTime(cal1, cal2));

        cal2.add(Calendar.HOUR, 1);
        assertFalse(DateUtils.isSameLocalTime(cal1, cal2));

        cal1.set(Calendar.HOUR_OF_DAY, 23);
        cal2.set(Calendar.HOUR_OF_DAY, 23);
        assertTrue(DateUtils.isSameLocalTime(cal1, cal2));

        cal1.set(Calendar.YEAR, 2022);
        assertFalse(DateUtils.isSameLocalTime(cal1, cal2));
    }
}
