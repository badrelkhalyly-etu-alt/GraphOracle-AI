package org.apache.commons.lang3;

import static org.junit.Assert.assertEquals;

import org.junit.Test;

public class SystemUtilsLLMTest {

    @Test
    public void testToJavaVersionInt() {
        assertEquals(120, SystemUtils.toJavaVersionInt("1.2"));
        assertEquals(131, SystemUtils.toJavaVersionInt("1.3.1"));
        assertEquals(160, SystemUtils.toJavaVersionInt("1.6.0_20"));
    }
}
