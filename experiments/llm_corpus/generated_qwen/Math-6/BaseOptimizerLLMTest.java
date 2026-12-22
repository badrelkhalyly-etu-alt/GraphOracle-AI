package org.apache.commons.math3.optim;

import static org.junit.Assert.*;
import org.junit.Before;
import org.junit.Test;
import org.mockito.Mockito;

public class BaseOptimizerLLMTest {

    private BaseOptimizer optimizer;
    private ConvergenceChecker<PAIR> mockChecker;

    @Before
    public void setUp() {
        mockChecker = Mockito.mock(ConvergenceChecker.class);
        optimizer = new BaseOptimizer(mockChecker);
    }

    @Test
    public void testConstructorInitialization() {
        assertNotNull(optimizer.getConvergenceChecker());
        assertEquals(0, optimizer.getEvaluations(). getCount());
        assertEquals(0, optimizer.getIterations(). getCount());
    }

    @Test(expected = NullPointerException.class)
    public void testConstructorWithNullChecker() {
        new BaseOptimizer(null);
    }

    @Test
    public void testIncrementEvaluations() {
        optimizer.incrementEvaluation();
        assertEquals(1, optimizer.getEvaluations(). getCount());
    }

    @Test
    public void testIncrementIterations() {
        optimizer.incrementIteration();
        assertEquals(1, optimizer.getIterations(). getCount());
    }
}
