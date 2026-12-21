package org.apache.commons.math3.ode;

import static org.junit.Assert.*;

import org.apache.commons.math3.ode.events.EventHandler;
import org.apache.commons.math3.ode.nonstiff.DormandPrince853Integrator;
import org.junit.Test;

public class AbstractIntegratorLLMTest {

    private static final FirstOrderDifferentialEquations LINEAR = new FirstOrderDifferentialEquations() {
        public int getDimension() { return 1; }
        public void computeDerivatives(double t, double[] y, double[] yDot) { yDot[0] = 1.0; }
    };

    private static class StopAt implements EventHandler {
        private final double tStop;
        int count = 0;
        StopAt(double tStop) { this.tStop = tStop; }
        public void init(double t0, double[] y0, double t) { }
        public double g(double t, double[] y) { return t - tStop; }
        public Action eventOccurred(double t, double[] y, boolean increasing) { count++; return Action.STOP; }
        public void resetState(double t, double[] y) { }
    }

    @Test
    public void testIntegrationWithoutEvents() {
        DormandPrince853Integrator integ = new DormandPrince853Integrator(1e-6, 1.0, 1e-10, 1e-10);
        double[] y = {0.0};
        double t = integ.integrate(LINEAR, 0.0, y, 5.0, y);
        assertEquals(5.0, t, 1e-10);
        assertEquals(5.0, y[0], 1e-8);
    }

    @Test
    public void testStopEvent() {
        DormandPrince853Integrator integ = new DormandPrince853Integrator(1e-6, 1.0, 1e-10, 1e-10);
        StopAt h = new StopAt(2.5);
        integ.addEventHandler(h, 0.1, 1e-10, 100);
        double[] y = {0.0};
        double t = integ.integrate(LINEAR, 0.0, y, 10.0, y);
        assertEquals(2.5, t, 1e-8);
        assertEquals(2.5, y[0], 1e-6);
        assertEquals(1, h.count);
    }

    @Test
    public void testTwoEventsFirstOneWins() {
        DormandPrince853Integrator integ = new DormandPrince853Integrator(1e-6, 10.0, 1e-10, 1e-10);
        StopAt early = new StopAt(3.0);
        StopAt late = new StopAt(4.0);
        integ.addEventHandler(late, 10.0, 1e-10, 100);
        integ.addEventHandler(early, 10.0, 1e-10, 100);
        double[] y = {0.0};
        double t = integ.integrate(LINEAR, 0.0, y, 10.0, y);
        assertEquals(3.0, t, 1e-8);
        assertEquals(1, early.count);
        assertEquals(0, late.count);
    }
}
