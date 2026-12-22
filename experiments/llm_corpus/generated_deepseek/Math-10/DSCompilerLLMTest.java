package org.apache.commons.math3.analysis.differentiation;

import org.apache.commons.math3.analysis.function.Add;
import org.apache.commons.math3.analysis.function.Divide;
import org.apache.commons.math3.analysis.function.Multiply;
import org.apache.commons.math3.analysis.function.RootN;
import org.apache.commons.math3.analysis.function.Atan;
import org.junit.Test;

import static org.junit.Assert.assertEquals;

public class DSCompilerLLMTest {

    @Test
    public void testAtan2() {
        // Create a DSCompiler instance
        DSCompiler compiler = new DSCompiler();

        // Create arrays for input and output
        double[] y = {1.0, 2.0, 3.0};
        double[] x = {4.0, 5.0, 6.0};
        double[] result = new double[3];

        // Call the atan2 method
        compiler.atan2(y, 0, x, 0, result, 0);

        // Create expected result
        double[] expectedResult = new double[3];
        double[] tmp1 = new double[compiler.getSize()];
        double[] tmp2 = new double[compiler.getSize()];
        compiler.multiply(x, 0, x, 0, tmp1, 0);
        compiler.multiply(y, 0, y, 0, tmp2, 0);
        compiler.add(tmp1, 0, tmp2, 0, tmp2, 0);
        compiler.rootN(tmp2, 0, 2, tmp1, 0);
        if (x[0] >= 0) {
            compiler.add(tmp1, 0, x, 0, tmp2, 0);
            compiler.divide(y, 0, tmp2, 0, tmp1, 0);
            compiler.atan(tmp1, 0, tmp2, 0);
            for (int i = 0; i < tmp2.length; ++i) {
                expectedResult[i] = 2 * tmp2[i];
            }
        } else {
            compiler.subtract(tmp1, 0, x, 0, tmp2, 0);
            compiler.divide(y, 0, tmp2, 0, tmp1, 0);
            compiler.atan(tmp1, 0, tmp2, 0);
            expectedResult[0] = ((tmp2[0] <= 0) ? -Math.PI : Math.PI) - 2 * tmp2[0];
            for (int i = 1; i < tmp2.length; ++i) {
                expectedResult[i] = -2 * tmp2[i];
            }
        }

        // Assert that the result is as expected
        assertEquals(expectedResult, result);
    }
}
