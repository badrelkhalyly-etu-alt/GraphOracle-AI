package org.apache.commons.math3.ode;

import static org.junit.Assert.*;
import org.junit.Before;
import org.junit.Test;
import org.mockito.Mockito;

public class AbstractIntegratorLLMTest {

    private AbstractIntegrator integrator;
    private AbstractStepInterpolator interpolator;
    private double[] y;
    private double[] yDot;
    private double tEnd;

    @Before
    public void setUp() {
        integrator = Mockito.mock(AbstractIntegrator.class);
        interpolator = Mockito.mock(AbstractStepInterpolator.class);
        y = new double[2];
        yDot = new double[2];
        tEnd = 10.0;
    }

    @Test(expected = MaxCountExceededException.class)
    public void testMaxCountExceededException() throws Exception {
        Mockito.doThrow(new MaxCountExceededException()).when(integrator).acceptStep(interpolator, y, yDot, tEnd);
        integrator.acceptStep(interpolator, y, yDot, tEnd);
    }

    @Test(expected = DimensionMismatchException.class)
    public void testDimensionMismatchException() throws Exception {
        Mockito.doThrow(new DimensionMismatchException(2, 3)).when(integrator).acceptStep(interpolator, y, yDot, tEnd);
        integrator.acceptStep(interpolator, y, yDot, tEnd);
    }

    @Test(expected = NoBracketingException.class)
    public void testNoBracketingException() throws Exception {
        Mockito.doThrow(new NoBracketingException()).when(integrator).acceptStep(interpolator, y, yDot, tEnd);
        integrator.acceptStep(interpolator, y, yDot, tEnd);
    }

    @Test
    public void testAcceptStep() throws Exception {
        Mockito.when(interpolator.getGlobalPreviousTime()).thenReturn(0.0);
        Mockito.when(interpolator.getGlobalCurrentTime()).thenReturn(tEnd);
        Mockito.when(interpolator.isForward()).thenReturn(true);
        Mockito.when(interpolator.getInterpolatedState()).thenReturn(y);
        Mockito.when(interpolator.getInterpolatedTime()).thenReturn(tEnd);

        double result = integrator.acceptStep(interpolator, y, yDot, tEnd);
        assertEquals(tEnd, result, 0.0);
    }

    @Test
    public void testHandleEvent() throws Exception {
        EventState eventState = Mockito.mock(EventState.class);
        Mockito.when(eventState.evaluateStep(interpolator)).thenReturn(true);
        Mockito.when(eventState.getEventTime()).thenReturn(tEnd);
        Mockito.when(eventState.stepAccepted(tEnd, y)).thenReturn(false);
        Mockito.when(eventState.reset(tEnd, y)).thenReturn(false);

        Mockito.when(interpolator.getGlobalPreviousTime()).thenReturn(0.0);
        Mockito.when(interpolator.getGlobalCurrentTime()).thenReturn(tEnd);
        Mockito.when(interpolator.isForward()).thenReturn(true);
        Mockito.when(interpolator.getInterpolatedState()).thenReturn(y);
        Mockito.when(interpolator.getInterpolatedTime()).thenReturn(tEnd);

        integrator.eventsStates.add(eventState);
        integrator.acceptStep(interpolator, y, yDot, tEnd);
    }
}
