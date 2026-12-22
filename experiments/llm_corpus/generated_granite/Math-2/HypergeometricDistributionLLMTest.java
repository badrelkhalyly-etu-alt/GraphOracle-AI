package org.apache.commons.math3.distribution;

import org.apache.commons.math3.distribution.HypergeometricDistribution;
import org.junit.Test;

public class HypergeometricDistributionLLMTest {

    @Test
    public void testHypergeometricDistributionLLM() {
        HypergeometricDistribution hypergeometricDistribution = new HypergeometricDistribution(10, 5, 3);
        assertEquals(hypergeometricDistribution.getNumericalMean(), 3.0, 0.001);
    }
}
