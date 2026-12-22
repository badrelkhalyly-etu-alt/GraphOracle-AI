package org.apache.commons.math3.distribution;

import org.apache.commons.math3.exception.NotStrictlyPositiveException;
import org.junit.Before;
import org.junit.Test;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertNotNull;
import static org.junit.Assert.assertTrue;

public class DiscreteDistributionLLMTest {

    private DiscreteDistribution<Integer> distribution;

    @Before
    public void setUp() {
        // Assume we have a DiscreteDistribution instance here
        // This is just a placeholder, you need to provide your own DiscreteDistribution instance
        distribution = new DiscreteDistribution<>();
    }

    @Test
    public void testSample() throws NotStrictlyPositiveException {
        int sampleSize = 10;
        Integer[] samples = distribution.sample(sampleSize);

        assertNotNull(samples);
        assertEquals(sampleSize, samples.length);

        for (Integer sample : samples) {
            assertTrue(sample >= 0);  // Assuming the distribution is non-negative
        }
    }

    @Test(expected = NotStrictlyPositiveException.class)
    public void testSampleWithNonPositiveSize() throws NotStrictlyPositiveException {
        int sampleSize = -1;
        distribution.sample(sampleSize);
    }
}
