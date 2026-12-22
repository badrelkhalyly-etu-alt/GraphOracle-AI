package org.apache.commons.math3.geometry.euclidean.threed;

import static org.junit.Assert.*;
import org.junit.Test;
import org.apache.commons.math3.geometry.euclidean.threed.Vector3D;
import org.apache.commons.math3.geometry.euclidean.threed.Line;
import org.apache.commons.math3.geometry.partitioning.Region.Location;

public class SubLineLLMTest {

    private static final double TOLERANCE = 1e-6;

    @Test
    public void testIntersectionIncludeEndPoints() {
        Line line1 = new Line(new Vector3D(0, 0, 0), new Vector3D(1, 1, 1));
        Line line2 = new Line(new Vector3D(1, 1, 1), new Vector3D(2, 2, 2));
        SubLine subLine1 = new SubLine(line1, -1, 1);
        SubLine subLine2 = new SubLine(line2, -1, 1);

        Vector3D intersection = subLine1.intersection(subLine2, true);
        assertNotNull(intersection);
        assertEquals(1, intersection.getX(), TOLERANCE);
        assertEquals(1, intersection.getY(), TOLERANCE);
        assertEquals(1, intersection.getZ(), TOLERANCE);
    }

    @Test
    public void testIntersectionExcludeEndPoints() {
        Line line1 = new Line(new Vector3D(0, 0, 0), new Vector3D(1, 1, 1));
        Line line2 = new Line(new Vector3D(1, 1, 1), new Vector3D(2, 2, 2));
        SubLine subLine1 = new SubLine(line1, -1, 1);
        SubLine subLine2 = new SubLine(line2, -1, 1);

        Vector3D intersection = subLine1.intersection(subLine2, false);
        assertNull(intersection);
    }

    @Test
    public void testNoIntersectionIncludeEndPoints() {
        Line line1 = new Line(new Vector3D(0, 0, 0), new Vector3D(1, 1, 1));
        Line line2 = new Line(new Vector3D(-1, -1, -1), new Vector3D(-2, -2, -2));
        SubLine subLine1 = new SubLine(line1, -1, 1);
        SubLine subLine2 = new SubLine(line2, -1, 1);

        Vector3D intersection = subLine1.intersection(subLine2, true);
        assertNull(intersection);
    }

    @Test
    public void testNoIntersectionExcludeEndPoints() {
        Line line1 = new Line(new Vector3D(0, 0, 0), new Vector3D(1, 1, 1));
        Line line2 = new Line(new Vector3D(-1, -1, -1), new Vector3D(-2, -2, -2));
        SubLine subLine1 = new SubLine(line1, -1, 1);
        SubLine subLine2 = new SubLine(line2, -1, 1);

        Vector3D intersection = subLine1.intersection(subLine2, false);
        assertNull(intersection);
    }
}
