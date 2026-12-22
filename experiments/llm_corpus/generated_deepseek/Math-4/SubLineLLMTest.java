package org.apache.commons.math3.geometry.euclidean.threed;

import org.apache.commons.math3.geometry.euclidean.threed.Line.Location;
import org.junit.Test;
import static org.junit.Assert.*;

public class SubLineLLMTest {

    @Test
    public void testIntersection_IncludeEndPoints_Intersects() {
        SubLine subLine1 = new SubLine(new Vector3D(0, 0, 0), new Vector3D(1, 1, 1));
        SubLine subLine2 = new SubLine(new Vector3D(0, 0, 0), new Vector3D(1, 1, 1));
        Vector3D expectedIntersection = new Vector3D(0, 0, 0);

        Vector3D intersection = subLine1.intersection(subLine2, true);

        assertEquals(expectedIntersection, intersection);
    }

    @Test
    public void testIntersection_IncludeEndPoints_DoesNotIntersect() {
        SubLine subLine1 = new SubLine(new Vector3D(0, 0, 0), new Vector3D(1, 1, 1));
        SubLine subLine2 = new SubLine(new Vector3D(2, 2, 2), new Vector3D(3, 3, 3));

        Vector3D intersection = subLine1.intersection(subLine2, true);

        assertNull(intersection);
    }

    @Test
    public void testIntersection_ExcludeEndPoints_Intersects() {
        SubLine subLine1 = new SubLine(new Vector3D(0, 0, 0), new Vector3D(1, 1, 1));
        SubLine subLine2 = new SubLine(new Vector3D(0.5, 0.5, 0.5), new Vector3D(1.5, 1.5, 1.5));
        Vector3D expectedIntersection = new Vector3D(1, 1, 1);

        Vector3D intersection = subLine1.intersection(subLine2, false);

        assertEquals(expectedIntersection, intersection);
    }

    @Test
    public void testIntersection_ExcludeEndPoints_DoesNotIntersect() {
        SubLine subLine1 = new SubLine(new Vector3D(0, 0, 0), new Vector3D(1, 1, 1));
        SubLine subLine2 = new SubLine(new Vector3D(2, 2, 2), new Vector3D(3, 3, 3));

        Vector3D intersection = subLine1.intersection(subLine2, false);

        assertNull(intersection);
    }
}
