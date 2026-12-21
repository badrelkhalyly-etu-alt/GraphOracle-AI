package org.apache.commons.lang3;
import static org.junit.Assert.*;
import java.util.Random;
import org.junit.Test;
public class RandomStringUtilsLLMTest {
    @Test public void zeroCountGivesEmpty() { assertEquals("", RandomStringUtils.random(0, 0, 0, true, true, null, new Random(1))); }
    @Test public void requestedLength() { assertEquals(7, RandomStringUtils.random(7, 0, 0, true, true, null, new Random(1)).length()); }
    @Test public void lettersAndDigitsOnly() {
        String s = RandomStringUtils.random(20, 0, 0, true, true, null, new Random(42));
        boolean ok = true;
        for (char c : s.toCharArray()) { ok &= Character.isLetterOrDigit(c); }
        assertTrue(ok);
    }
    @Test public void charsFromSuppliedSet() {
        char[] set = {'a', 'b', 'c'};
        String s = RandomStringUtils.random(10, 0, 0, false, false, set, new Random(3));
        boolean ok = true;
        for (char c : s.toCharArray()) { ok &= (c == 'a' || c == 'b' || c == 'c'); }
        assertTrue(ok);
    }
    @Test public void sameSeedSameString() {
        assertEquals(RandomStringUtils.random(8, 0, 0, true, false, null, new Random(5)),
                     RandomStringUtils.random(8, 0, 0, true, false, null, new Random(5)));
    }
}
