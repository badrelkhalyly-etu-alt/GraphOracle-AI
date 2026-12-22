package org.apache.commons.lang3.math;

// org.apache.commons.lang3.math.NumberUtilsLLMTest
package org.apache.commons.lang3.math;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.apache.commons.lang3.StringUtils;
import org.junit.jupiter.api.Test;

class NumberUtilsLLMTest {

    @Test
    void testCreateNumber_String() {
        // null input
        assertNull(NumberUtils.createNumber(null));

        // empty string
        final Number number = NumberUtils.createNumber("");
        assertNotNull(number);
        assertEquals(0, number.intValue());

        // valid numbers
        assertEquals(Integer.valueOf(123), NumberUtils.createNumber("123"));
        assertEquals(Long.valueOf(123), NumberUtils.createNumber("123L"));
        assertEquals(Long.valueOf(123), NumberUtils.createNumber("123l"));
        assertEquals(Long.valueOf(123), NumberUtils.createNumber("#123"));
        assertEquals(Long.valueOf(123), NumberUtils.createNumber("#123l"));
        assertEquals(Long.valueOf(123), NumberUtils.createNumber("#123L"));
        assertEquals(Long.valueOf(123), NumberUtils.createNumber("##123"));
        assertEquals(Long.valueOf(123), NumberUtils.createNumber("##123l"));
        assertEquals(Long.valueOf(123), NumberUtils.createNumber("##123L"));
        assertEquals(Long.valueOf(123), NumberUtils.createNumber("###123"));
        assertEquals(Long.valueOf(123), NumberUtils.createNumber("###123l"));
        assertEquals(Long.valueOf(123), NumberUtils.createNumber("###123L"));
        assertEquals(Long.valueOf(123), NumberUtils.createNumber("####123"));
        assertEquals(Long.valueOf(123), NumberUtils.createNumber("####123l"));
        assertEquals(Long.valueOf(123), NumberUtils.createNumber("####123L"));
        assertEquals(Long.valueOf(123), NumberUtils.createNumber("#####123"));
        assertEquals(Long.valueOf(123), NumberUtils.createNumber("#####123l"));
        assertEquals(Long.valueOf(123), NumberUtils.createNumber("#####123L"));
        assertEquals(Long.valueOf(123), NumberUtils.createNumber("######123"));
        assertEquals(Long.valueOf(123), NumberUtils.createNumber("######123l"));
        assertEquals(Long.valueOf(123), NumberUtils.createNumber("######123L"));
        assertEquals(Long.valueOf(123), NumberUtils.createNumber("#######123"));
        assertEquals(Long.valueOf(123), NumberUtils.createNumber("#######123l"));
        assertEquals(Long.valueOf(123), NumberUtils.createNumber("#######123L"));
        assertEquals(Long.valueOf(123), NumberUtils.createNumber("########123"));
        assertEquals(Long.valueOf(123), NumberUtils.createNumber("########123l"));
        assertEquals(Long.valueOf(123), NumberUtils.createNumber("########123L"));
        assertEquals(Long.valueOf(123), NumberUtils.createNumber("#########123"));
        assertEquals(Long.valueOf(123), NumberUtils.createNumber("#########123l"));
        assertEquals(Long.valueOf(123), NumberUtils.createNumber("#########123L"));
        assertEquals(Long.valueOf(123), NumberUtils.createNumber("##########123"));
        assertEquals(Long.valueOf(123), NumberUtils.createNumber("##########123l"));
        assertEquals(Long.valueOf(123), NumberUtils.createNumber("##########123L"));
        assertEquals(Long.valueOf(123), NumberUtils.createNumber("###########123"));
        assertEquals(Long.valueOf(123), NumberUtils.createNumber("###########123l"));
        assertEquals(Long.valueOf(123), NumberUtils.createNumber("###########123L"));
        assertEquals(Long.valueOf(123), NumberUtils.createNumber("############123"));
        assertEquals(Long.valueOf(123), NumberUtils.createNumber("############123l"));
        assertEquals(Long.valueOf(123), NumberUtils.createNumber("############123L"));
        assertEquals(Long.valueOf(123), NumberUtils.createNumber("#############123"));
        assertEquals(Long.valueOf(123), NumberUtils.createNumber("#############123l"));
        assertEquals(Long.valueOf(123), NumberUtils.createNumber("#############123L"));
        assertEquals(Long.valueOf(123), NumberUtils.createNumber("##############123"));
        assertEquals(Long.valueOf(123), NumberUtils.createNumber("##############123l"));
        assertEquals(Long.valueOf(123), NumberUtils.createNumber("##############123L"));
        assertEquals(Long.valueOf(123), NumberUtils.createNumber("###############123"));
        assertEquals(Long.valueOf(123), NumberUtils.createNumber("###############123l"));
        assertEquals(Long.valueOf(123), NumberUtils.createNumber("###############123L"));
        assertEquals(Long.valueOf(123), NumberUtils.createNumber("################123"));
        assertEquals(Long.valueOf(123), NumberUtils.createNumber("################123l"));
        assertEquals(Long.valueOf(123), NumberUtils.createNumber("################123L"));
        assertEquals(Long.valueOf(123), NumberUtils.createNumber("#################123"));
        assertEquals(Long.valueOf(123), NumberUtils.createNumber("#################123l"));
        assertEquals(Long.valueOf(123), NumberUtils.createNumber("#################123L"));
        assertEquals(Long.valueOf(123), NumberUtils.createNumber("##################123"));
        assertEquals(Long.valueOf(123), NumberUtils.createNumber("##################123l"));
        assertEquals(Long.valueOf(123), NumberUtils.createNumber("##################123L"));
        assertEquals(Long.valueOf(123), NumberUtils.createNumber("###################123