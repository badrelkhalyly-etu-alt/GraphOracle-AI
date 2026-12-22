package org.apache.commons.lang3;

import org.junit.Test;
import static org.junit.Assert.*;

public class SystemUtilsLLMTest {

    @Test
    public void testToJavaVersionInt_12() {
        float result = SystemUtils.toJavaVersionInt("1.2");
        assertEquals(120, result, 0);
    }

    @Test
    public void testToJavaVersionInt_131() {
        float result = SystemUtils.toJavaVersionInt("1.3.1");
        assertEquals(131, result, 0);
    }

    @Test
    public void testToJavaVersionInt_160() {
        float result = SystemUtils.toJavaVersionInt("1.6.0_20");
        assertEquals(160, result, 0);
    }

    @Test
    public void testToJavaVersionInt_17() {
        float result = SystemUtils.toJavaVersionInt("1.7");
        assertEquals(170, result, 0);
    }

    @Test
    public void testToJavaVersionInt_18() {
        float result = SystemUtils.toJavaVersionInt("1.8");
        assertEquals(180, result, 0);
    }

    @Test
    public void testToJavaVersionInt_19() {
        float result = SystemUtils.toJavaVersionInt("1.9");
        assertEquals(190, result, 0);
    }

    @Test
    public void testToJavaVersionInt_110() {
        float result = SystemUtils.toJavaVersionInt("1.10");
        assertEquals(110, result, 0);
    }

    @Test
    public void testToJavaVersionInt_111() {
        float result = SystemUtils.toJavaVersionInt("1.11");
        assertEquals(111, result, 0);
    }

    @Test
    public void testToJavaVersionInt_112() {
        float result = SystemUtils.toJavaVersionInt("1.12");
        assertEquals(112, result, 0);
    }

    @Test
    public void testToJavaVersionInt_113() {
        float result = SystemUtils.toJavaVersionInt("1.13");
        assertEquals(113, result, 0);
    }

    @Test
    public void testToJavaVersionInt_114() {
        float result = SystemUtils.toJavaVersionInt("1.14");
        assertEquals(114, result, 0);
    }

    @Test
    public void testToJavaVersionInt_115() {
        float result = SystemUtils.toJavaVersionInt("1.15");
        assertEquals(115, result, 0);
    }

    @Test
    public void testToJavaVersionInt_116() {
        float result = SystemUtils.toJavaVersionInt("1.16");
        assertEquals(116, result, 0);
    }

    @Test
    public void testToJavaVersionInt_117() {
        float result = SystemUtils.toJavaVersionInt("1.17");
        assertEquals(117, result, 0);
    }

    @Test
    public void testToJavaVersionInt_118() {
        float result = SystemUtils.toJavaVersionInt("1.18");
        assertEquals(118, result, 0);
    }
}
