package org.apache.commons.lang3;
import static org.junit.Assert.*;
import org.junit.Test;
public class SystemUtilsVersionLLMTest {
    @Test public void java12() { assertEquals(120, SystemUtils.toJavaVersionInt("1.2")); }
    @Test public void java131() { assertEquals(131, SystemUtils.toJavaVersionInt("1.3.1")); }
    @Test public void java16WithUpdate() { assertEquals(160, SystemUtils.toJavaVersionInt("1.6.0_20")); }
}
