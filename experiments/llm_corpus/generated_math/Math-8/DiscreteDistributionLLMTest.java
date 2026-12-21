package org.apache.commons.math3.distribution;

import static org.junit.Assert.*;

import java.util.ArrayList;
import java.util.List;
import org.apache.commons.math3.exception.NotStrictlyPositiveException;
import org.apache.commons.math3.util.Pair;
import org.junit.Test;

public class DiscreteDistributionLLMTest {

    private static DiscreteDistribution<Object> mixed() {
        List<Pair<Object, Double>> list = new ArrayList<Pair<Object, Double>>();
        list.add(new Pair<Object, Double>(new Object() { }, 0.0));
        list.add(new Pair<Object, Double>(new Object() { }, 1.0));
        return new DiscreteDistribution<Object>(list);
    }

    @Test
    public void testSampleSize() {
        List<Pair<String, Double>> list = new ArrayList<Pair<String, Double>>();
        list.add(new Pair<String, Double>("a", 0.5));
        list.add(new Pair<String, Double>("b", 0.5));
        DiscreteDistribution<String> d = new DiscreteDistribution<String>(list);
        String[] s = d.sample(10);
        assertEquals(10, s.length);
        for (String x : s) {
            assertTrue(x.equals("a") || x.equals("b"));
        }
    }

    @Test
    public void testSingletonAlwaysSampled() {
        List<Pair<String, Double>> list = new ArrayList<Pair<String, Double>>();
        list.add(new Pair<String, Double>("only", 1.0));
        DiscreteDistribution<String> d = new DiscreteDistribution<String>(list);
        String[] s = d.sample(5);
        assertEquals("only", s[0]);
        assertEquals("only", s[4]);
    }

    @Test
    public void testHeterogeneousTypes() {
        Object[] s = mixed().sample(3);
        assertEquals(3, s.length);
        assertNotNull(s[0]);
    }

    @Test(expected = NotStrictlyPositiveException.class)
    public void testZeroSampleSize() {
        List<Pair<String, Double>> list = new ArrayList<Pair<String, Double>>();
        list.add(new Pair<String, Double>("a", 1.0));
        new DiscreteDistribution<String>(list).sample(0);
    }
}
