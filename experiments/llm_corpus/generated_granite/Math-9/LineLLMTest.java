package org.apache.commons.math3.geometry.euclidean.threed;

import org.apache.commons.math3.geometry.euclidean.threed.Euclidean3D;
import org.apache.commons.math3.geometry.euclidean.threed.Line;
import org.apache.commons.math3.geometry.euclidean.threed.Vector3D;
import org.junit.Assert;
import org.junit.Test;

public class LineLLMTest {

    @Test
    public void testRevert() {
        Line line = new Line(new Vector3D(1, 2, 3), new Vector3D(4, 5, 6), new Euclidean3D());
        Line reverted = line.revert();
        Assert.assertEquals(new Vector3D(1, 2, 3), reverted.getOrigin());
        Assert.assertEquals(new Vector3D(-4, -5, -6), reverted.getDirection());
    }
}
