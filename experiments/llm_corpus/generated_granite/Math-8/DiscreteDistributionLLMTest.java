package org.apache.commons.math3.distribution;

import org.apache.commons.math3.exception.NotStrictlyPositiveException;
import org.apache.commons.math3.exception.util.LocalizedFormats;
import org.junit.Test;

public class DiscreteDistributionLLMTest {

    @Test
    public void testSample() {
        // arrange
        DiscreteDistribution<Integer> distribution = new DiscreteDistribution<Integer>() {
            @Override
            public double probability(Integer value) {
                return 0;
            }

            @Override
            public double logProbability(Integer value) {
                return 0;
            }

            @Override
            public Integer[] getSupport() {
                return new Integer[0];
            }

            @Override
            public Integer sample() {
                return 0;
            }
        };

        // act
        Integer[] result = distribution.sample(1);

        // assert
        assertEquals(1, result.length);
    }
}
