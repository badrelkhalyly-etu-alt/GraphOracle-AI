package org.apache.commons.math3.geometry.euclidean.threed;

import static org.junit.Assert.*;

import org.junit.Test;

public class LineLLMTest {

    @Test
    public void testRevertDirection() {
        Line line = new Line(new Vector3D(1, 2, 3), new Vector3D(2, 4, 6));
        Line reverted = line.revert();
        Vector3D expected = line.getDirection().negate();
        assertEquals(0.0, expected.subtract(reverted.getDirection()).getNorm(), 1e-15);
    }

    @Test
    public void testRevertKeepsPoints() {
        Line line = new Line(new Vector3D(0, 0, 1), new Vector3D(1, 0, 1));
        Line reverted = line.revert();
        assertTrue(reverted.contains(new Vector3D(0, 0, 1)));
        assertTrue(reverted.contains(new Vector3D(5, 0, 1)));
    }

    @Test
    public void testRevertTwiceIsSameDirection() {
        Line line = new Line(new Vector3D(1653345.6696423641, 6170370.041579291, 90000),
                             new Vector3D(1650757.5050732433, 6160710.879908984, 0.9));
        Line twice = line.revert().revert();
        assertEquals(0.0, line.getDirection().subtract(twice.getDirection()).getNorm(), 1e-12);
    }

    @Test
    public void testRevertedDirectionIsExactNegation() {
        Line line = new Line(new Vector3D(1653345.6696423641, 6170370.041579291, 90000),
                             new Vector3D(1650757.5050732433, 6160710.879908984, 0.9));
        Vector3D expected = line.getDirection().negate();
        Line reverted = line.revert();
        assertArrayEquals(expected.toArray(), reverted.getDirection().toArray(), 0);
    }
}
