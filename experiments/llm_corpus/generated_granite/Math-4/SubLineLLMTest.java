package org.apache.commons.math3.geometry.euclidean.threed;

import org.apache.commons.math3.geometry.euclidean.threed.Vector3D;
import org.apache.commons.math3.geometry.euclidean.threed.Line;
import org.apache.commons.math3.geometry.euclidean.threed.SubLine;
import org.junit.Test;
import static org.junit.Assert.*;

public class SubLineLLMTest {

    @Test
    public void testIntersection() {
        Line line = new Line(new Vector3D(0, 0, 0), new Vector3D(1, 1, 1), 1.0e-10);
        SubLine subLine = new SubLine(line, new Vector3D(0, 0, 0), new Vector3D(1, 1, 1));

        Vector3D intersection = subLine.intersection(subLine, true);
        assertEquals(new Vector3D(0, 0, 0), intersection);

        intersection = subLine.intersection(subLine, false);
        assertEquals(new Vector3D(0, 0, 0), intersection);
    }
}
