package org.apache.commons.math3.geometry.euclidean.threed;

import static org.junit.Assert.*;

import org.junit.Test;

public class SubLineLLMTest {

    @Test
    public void testIntersectionInside() {
        SubLine s1 = new SubLine(new Vector3D(-1, 0, 0), new Vector3D(1, 0, 0));
        SubLine s2 = new SubLine(new Vector3D(0, -1, 0), new Vector3D(0, 1, 0));
        Vector3D p = s1.intersection(s2, true);
        assertNotNull(p);
        assertEquals(0.0, p.distance(Vector3D.ZERO), 1e-10);
        assertNotNull(s1.intersection(s2, false));
    }

    @Test
    public void testIntersectionAtEndPoint() {
        SubLine s1 = new SubLine(new Vector3D(0, 0, 0), new Vector3D(1, 0, 0));
        SubLine s2 = new SubLine(new Vector3D(0, 0, 0), new Vector3D(0, 1, 0));
        assertNotNull(s1.intersection(s2, true));
        assertNull(s1.intersection(s2, false));
    }

    @Test
    public void testNoIntersectionOutsideRange() {
        SubLine s1 = new SubLine(new Vector3D(0, 0, 0), new Vector3D(1, 0, 0));
        SubLine s2 = new SubLine(new Vector3D(2, -1, 0), new Vector3D(2, 1, 0));
        assertNull(s1.intersection(s2, true));
        assertNull(s1.intersection(s2, false));
    }

    @Test
    public void testSkewLinesDoNotIntersect() {
        SubLine s1 = new SubLine(new Vector3D(0, 0, 0), new Vector3D(1, 0, 0));
        SubLine s2 = new SubLine(new Vector3D(0, 0, 1), new Vector3D(0, 1, 1));
        assertNull(s1.intersection(s2, true));
    }
}
