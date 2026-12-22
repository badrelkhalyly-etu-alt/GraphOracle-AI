package org.apache.commons.math3.distribution;

import static org.junit.Assert.*;
import org.junit.Before;
import org.junit.Test;

public class DiscreteDistributionLLMTest {

    private DiscreteDistribution<Integer> discreteDistribution;

    @Before
    public void setUp() {
        // Initialize your DiscreteDistribution instance here
        // For example:
        // discreteDistribution = new YourDiscreteDistributionImplementation();
    }

    @Test(expected = NotStrictlyPositiveException.class)
    public void testSampleWithNonPositiveSampleSize() {
        discreteDistribution.sample(-1);
    }

    @Test
    public void testSampleWithZeroSampleSize() {
        try {
            discreteDistribution.sample(0);
        } catch (NotStrictlyPositiveException e) {
            fail("Expected NotStrictlyPositiveException but got " + e.getMessage());
        }
    }

    @Test
    public void testSampleWithPositiveSampleSize() {
        int sampleSize = 5;
        Integer[] sample = discreteDistribution.sample(sampleSize);
        assertNotNull("Sample should not be null", sample);
        assertEquals("Sample size should match requested size", sampleSize, sample.length);
    }

    @Test
    public void testSampleValues() {
        int sampleSize = 10;
        Integer[] sample = discreteDistribution.sample(sampleSize);
        for (Integer value : sample) {
            assertTrue("All sampled values should be within the distribution's range",
                       discreteDistribution.cumulativeProbability(value) > 0);
        }
    }
}
