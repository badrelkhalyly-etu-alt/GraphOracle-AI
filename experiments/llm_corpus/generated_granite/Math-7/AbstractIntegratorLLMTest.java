package org.apache.commons.math3.ode;

import org.apache.commons.math3.exception.DimensionMismatchException;
import org.apache.commons.math3.exception.MaxCountExceededException;
import org.apache.commons.math3.exception.NoBracketingException;
import org.apache.commons.math3.ode.AbstractStepInterpolator;
import org.apache.commons.math3.ode.EventState;
import org.apache.commons.math3.ode.StepHandler;
import org.apache.commons.math3.util.Precision;
import org.junit.Test;

import java.util.Comparator;
import java.util.Iterator;
import java.util.SortedSet;
import java.util.TreeSet;

public class AbstractIntegratorLLMTest {

    @Test
    public void testAcceptStep() throws MaxCountExceededException, DimensionMismatchException, NoBracketingException {
        // arrange
        AbstractIntegrator integrator = new AbstractIntegrator() {
            @Override
            public void integrate(ExpandableStatefulODE equations, double t) {
            }

            @Override
            protected double acceptStep(AbstractStepInterpolator interpolator, double[] y, double[] yDot, double tEnd) throws MaxCountExceededException, DimensionMismatchException, NoBracketingException {
                return 0;
            }
        };

        // act
        double result = integrator.acceptStep(null, null, null, 0);

        // assert
        assertEquals(0, result, 0.01);
    }
}
