package org.apache.commons.codec.binary;

import org.apache.commons.codec.binary.Base64;
import org.junit.Assert;
import org.junit.Test;

public class Base64LLMTest {

    @Test
    public void testEncodeBase64String() {
        // Test with null input
        Assert.assertNull(Base64.encodeBase64String(null));

        // Test with empty input
        Assert.assertEquals("", Base64.encodeBase64String(new byte[0]));

        // Test with non-empty input
        byte[] binaryData = {1, 2, 3, 4, 5};
        Assert.assertEquals("AQIDBAU=", Base64.encodeBase64String(binaryData));

        // Test with non-empty input containing non-ASCII characters
        binaryData = new byte[]{1, 2, 3, 255, 254, 253};
        Assert.assertEquals("AQID/+X+5f7l/g==", Base64.encodeBase64String(binaryData));
    }
}
