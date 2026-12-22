package org.apache.commons.cli2.option;

import org.junit.Test;
import org.junit.runner.RunWith;
import org.mockito.Mock;
import org.mockito.junit.MockitoJUnitRunner;
import org.apache.commons.cli2.WriteableCommandLine;
import org.apache.commons.cli2.OptionException;

import static org.mockito.Mockito.*;
import static org.junit.Assert.*;

@RunWith(MockitoJUnitRunner.class)
public class GroupImplLLMTest {

    @Mock
    private WriteableCommandLine commandLine;

    @Mock
    private GroupImpl group;

    @Test
    public void testValidate_tooManyOptions() throws OptionException {
        // Setup
        when(group.getMaximum()).thenReturn(1);
        when(commandLine.hasOption(any())).thenReturn(true);

        // Call the method under test
        group.validate(commandLine);

        // Verify that an OptionException is thrown
        assertThrows(OptionException.class, () -> group.validate(commandLine));
    }

    @Test
    public void testValidate_tooFewOptions() throws OptionException {
        // Setup
        when(group.getMinimum()).thenReturn(2);
        when(commandLine.hasOption(any())).thenReturn(true);

        // Call the method under test
        group.validate(commandLine);

        // Verify that an OptionException is thrown
        assertThrows(OptionException.class, () -> group.validate(commandLine));
    }

    @Test
    public void testValidate_validOptions() throws OptionException {
        // Setup
        when(group.getMinimum()).thenReturn(1);
        when(group.getMaximum()).thenReturn(1);
        when(commandLine.hasOption(any())).thenReturn(true);

        // Call the method under test
        group.validate(commandLine);

        // Verify that no exception is thrown
        assertDoesNotThrow(() -> group.validate(commandLine));
    }
}
