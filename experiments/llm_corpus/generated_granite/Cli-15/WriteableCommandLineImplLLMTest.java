package org.apache.commons.cli2.commandline;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertNotNull;
import static org.junit.Assert.assertNull;
import static org.junit.Assert.assertTrue;

import java.util.Collections;
import java.util.List;

import org.apache.commons.cli2.Option;
import org.junit.Test;

public class WriteableCommandLineImplLLMTest {

    @Test
    public void testEmptyList() {
        WriteableCommandLineImpl commandLine = new WriteableCommandLineImpl();
        List<String> values = commandLine.getValues(null, Collections.emptyList());
        assertNotNull(values);
        assertTrue(values.isEmpty());
    }

    @Test
    public void testNullList() {
        WriteableCommandLineImpl commandLine = new WriteableCommandLineImpl();
        List<String> values = commandLine.getValues(null, null);
        assertNotNull(values);
        assertTrue(values.isEmpty());
    }

    @Test
    public void testNullOption() {
        WriteableCommandLineImpl commandLine = new WriteableCommandLineImpl();
        List<String> values = commandLine.getValues(null, Collections.singletonList("foo"));
        assertNotNull(values);
        assertEquals(1, values.size());
        assertEquals("foo", values.get(0));
    }

    @Test
    public void testNullOptionAndDefault() {
        WriteableCommandLineImpl commandLine = new WriteableCommandLineImpl();
        List<String> values = commandLine.getValues(null, null);
        assertNotNull(values);
        assertTrue(values.isEmpty());
    }

    @Test
    public void testOptionWithNoDefault() {
        WriteableCommandLineImpl commandLine = new WriteableCommandLineImpl();
        List<String> values = commandLine.getValues(null, Collections.emptyList());
        assertNotNull(values);
        assertTrue(values.isEmpty());
    }

    @Test
    public void testOptionWithDefault() {
        WriteableCommandLineImpl commandLine = new WriteableCommandLineImpl();
        List<String> values = commandLine.getValues(null, Collections.singletonList("foo"));
        assertNotNull(values);
        assertEquals(1, values.size());
        assertEquals("foo", values.get(0));
    }

    @Test
    public void testOptionWithDefaultAndNoValue() {
        WriteableCommandLineImpl commandLine = new WriteableCommandLineImpl();
        List<String> values = commandLine.getValues(null, Collections.singletonList("foo"));
        assertNotNull(values);
        assertEquals(1, values.size());
        assertEquals("foo", values.get(0));
    }

    @Test
    public void testOptionWithValue() {
        WriteableCommandLineImpl commandLine = new WriteableCommandLineImpl();
        List<String> values = commandLine.getValues(null, Collections.singletonList("foo"));
        assertNotNull(values);
        assertEquals(1, values.size());
        assertEquals("foo", values.get(0));
    }

    @Test
    public void testOptionWithValueAndDefault() {
        WriteableCommandLineImpl commandLine = new WriteableCommandLineImpl();
        List<String> values = commandLine.getValues(null, Collections.singletonList("foo"));
        assertNotNull(values);
        assertEquals(1, values.size());
        assertEquals("foo", values.get(0));
    }
}
