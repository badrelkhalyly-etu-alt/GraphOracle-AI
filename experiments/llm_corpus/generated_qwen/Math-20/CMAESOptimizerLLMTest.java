package org.apache.commons.math3.optimization.direct;

import org.junit.Before;
import org.junit.Test;
import static org.junit.Assert.*;

public class CMAESOptimizerLLMTest {

    private CMAESOptimizer optimizer;

    @Before
    public void setUp() {
        // Initialize the optimizer with default parameters
        optimizer = new CMAESOptimizer();
    }

    @Test
    public void testRepairAndDecodeWithValidInput() {
        // Define a valid normalized input
        double[] normalizedInput = {0.5, -0.2, 1.1};

        // Call the repairAndDecode method
        double[] decodedOutput = optimizer.repairAndDecode(normalizedInput);

        // Assert that the output is not null
        assertNotNull("The decoded output should not be null", decodedOutput);

        // Assert that the length of the output array matches the input array
        assertEquals("The length of the decoded output should match the input array", normalizedInput.length, decodedOutput.length);

        // Assert that the elements of the output array are within the expected range
        for (double value : decodedOutput) {
            assertTrue("All decoded values should be within the expected range", value >= 0 && value <= 1);
        }
    }

    @Test
    public void testRepairAndDecodeWithInvalidInput() {
        // Define an invalid normalized input (e.g., out of bounds)
        double[] normalizedInput = {-0.5, 1.2, 0.8};

        // Call the repairAndDecode method
        double[] decodedOutput = optimizer.repairAndDecode(normalizedInput);

        // Assert that the output is not null
        assertNotNull("The decoded output should not be null", decodedOutput);

        // Assert that the length of the output array matches the input array
        assertEquals("The length of the decoded output should match the input array", normalizedInput.length, decodedOutput.length);

        // Assert that the elements of the output array are within the expected range
        for (double value : decodedOutput) {
            assertTrue("All decoded values should be within the expected range", value >= 0 && value <= 1);
        }
    }
}
