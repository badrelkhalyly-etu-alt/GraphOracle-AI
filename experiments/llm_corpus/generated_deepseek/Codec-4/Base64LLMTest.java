package org.apache.commons.codec.binary;

import org.junit.Test;
import static org.junit.Assert.*;

public class Base64LLMTest {

    @Test
    public void testBase64Constructor() {
        Base64 base64 = new Base64();

        assertNotNull(base64);
    }

    @Test
    public void testBase64ConstructorWithParameter() {
        Base64 base64 = new Base64(true);

        assertNotNull(base64);
    }
}
