package org.apache.commons.math3.geometry.euclidean.threed;

import org.apache.commons.math3.geometry.Vector3D;
import org.junit.Test;
import static org.junit.Assert.*;

public class LineLLMTest {

    @Test
    public void testRevert() {
        // Create a Line instance with a zero vector as the origin and a direction vector
        Vector3D origin = new Vector3D(0, 0, 0);
        Vector3D direction = new Vector3D(1, 1, 1);
        Line line = new Line(origin, direction);

        // Call the revert method
        Line revertedLine = line.revert();

        // Assert that the origin of the reverted line is the same as the zero vector
        assertEquals(Vector3D.ZERO, revertedLine.getOrigin());

        // Assert that the direction of the reverted line is the opposite of the original direction
        assertEquals(new Vector3D(0, 0, 0).subtract(direction), revertedLine.getDirection());
    }
}
