package org.apache.commons.lang.time;

import org.apache.commons.lang.time.DateUtils;
import org.junit.Test;
import java.util.Calendar;
import static org.junit.Assert.*;

public class DateUtilsLLMTest {

    @Test
    public void testModify() {
        // Create a Calendar object
        Calendar calendar = Calendar.getInstance();

        // Set the date to a specific value
        calendar.set(2022, Calendar.JANUARY, 1, 10, 30, 0);

        // Call the modify method
        DateUtils.modify(calendar, Calendar.DATE, true);

        // Assert the expected results
        assertEquals(2, calendar.get(Calendar.DATE));
        assertEquals(Calendar.JANUARY, calendar.get(Calendar.MONTH));
        assertEquals(2022, calendar.get(Calendar.YEAR));
    }
}
