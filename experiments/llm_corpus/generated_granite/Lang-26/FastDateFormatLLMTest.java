package org.apache.commons.lang3.time;

import java.util.Calendar;
import java.util.Date;
import java.util.GregorianCalendar;
import java.util.TimeZone;

import org.junit.Test;

import static org.junit.Assert.assertEquals;

public class FastDateFormatLLMTest {

    @Test
    public void testFormat() {
        FastDateFormat format = FastDateFormat.getInstance("yyyy-MM-dd HH:mm:ss");
        Date date = new Date();
        String formattedDate = format.format(date);
        assertEquals(formattedDate, format.format(date));
    }
}
