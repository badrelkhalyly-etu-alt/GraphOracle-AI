package org.apache.commons.math3.geometry.euclidean.threed;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertNotNull;
import static org.junit.Assert.assertTrue;

import org.apache.commons.math3.geometry.euclidean.threed.Vector3D;
import org.junit.Before;
import org.junit.Test;

public class LineLLMTest {

    private Vector3D zero;
    private Vector3D direction;
    private Line originalLine;
    private Line reversedLine;

    @Before
    public void setUp() {
        zero = Vector3D.ZERO;
        direction = new Vector3D(1, 2, 3);
        originalLine = new Line(zero, direction);
        reversedLine = originalLine.revert();
    }

    @Test
    public void testRevertDirection() {
        assertEquals("The direction of the reversed line should be the negative of the original direction",
                     direction.negate(),
                     reversedLine.getDirection());
    }

    @Test
    public void testRevertOrigin() {
        assertEquals("The origin of the reversed line should remain unchanged",
                     zero,
                     reversedLine.getPointAt(0));
    }

    @Test
    public void testRevertNotSameInstance() {
        assertTrue("The reversed line should not be the same instance as the original line",
                    !originalLine.equals(reversedLine));
    }

    @Test
    public void testRevertNotNull() {
        assertNotNull("The reversed line should not be null",
                      reversedLine);
    }
}
