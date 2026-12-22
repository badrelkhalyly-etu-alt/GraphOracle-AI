package org.apache.commons.lang3.time;

import org.apache.commons.lang3.time.FastDateFormat;
import org.junit.Test;
import static org.junit.Assert.*;

import java.util.Date;
import java.util.Calendar;
import java.util.GregorianCalendar;
import java.util.TimeZone;

public class FastDateFormatLLMTest {

    @Test
    public void testFormat() {
        // Create a FastDateFormat instance
        FastDateFormat fdf = FastDateFormat.getInstance();

        // Create a Date object
        Date date = new Date();

        // Format the date
        String formattedDate = fdf.format(date);

        // Assert that the formatted date is not null
        assertNotNull(formattedDate);

        // Assert that the formatted date is a string
        assertTrue(formattedDate instanceof String);

        // Assert that the formatted date is not an empty string
        assertFalse(formattedDate.isEmpty());

        // Assert that the formatted date is not the same as the original date
        assertNotEquals(date.toString(), formattedDate);

        // Assert that the formatted date is in the correct format
        // This assertion will depend on the FastDateFormat's pattern
        // For example, if the pattern is "yyyy-MM-dd", the formatted date should match this pattern
    }
}
