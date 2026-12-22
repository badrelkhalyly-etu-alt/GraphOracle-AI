package org.apache.commons.cli2.option;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertNotNull;
import static org.junit.Assert.assertNull;
import static org.junit.Assert.assertTrue;

import java.util.ArrayList;
import java.util.Iterator;
import java.util.List;

import org.apache.commons.cli2.CommandLine;
import org.apache.commons.cli2.Option;
import org.apache.commons.cli2.WriteableCommandLine;
import org.apache.commons.cli2.resource.ResourceConstants;
import org.junit.Before;
import org.junit.Test;

public class GroupImplLLMTest {

    private GroupImpl group;
    private List<Option> options;
    private CommandLine commandLine;

    @Before
    public void setUp() {
        group = new GroupImpl("group", "description");
        options = new ArrayList<>();
        commandLine = new CommandLine();
    }

    @Test
    public void testValidate_NoOptions() throws Exception {
        group.setMinimum(1);
        group.setMaximum(1);

        try {
            group.validate(new WriteableCommandLine());
        } catch (OptionException e) {
            assertEquals(ResourceConstants.MISSING_OPTION, e.getResourceKey());
        }
    }

    @Test
    public void testValidate_TooManyOptions() throws Exception {
        Option option1 = new Option("a", "option1", false, "Description");
        Option option2 = new Option("b", "option2", false, "Description");

        options.add(option1);
        options.add(option2);
        group.setOptions(options);
        group.setMinimum(1);
        group.setMaximum(1);

        commandLine.addOption(option1);
        commandLine.addOption(option2);

        try {
            group.validate(new WriteableCommandLine(commandLine));
        } catch (OptionException e) {
            assertEquals(ResourceConstants.UNEXPECTED_TOKEN, e.getResourceKey());
            assertEquals(option2, e.getOption());
        }
    }

    @Test
    public void testValidate_RequiredOptionMissing() throws Exception {
        Option option = new Option("a", "option", true, "Description");
        option.setRequired(true);

        options.add(option);
        group.setOptions(options);
        group.setMinimum(1);
        group.setMaximum(1);

        try {
            group.validate(new WriteableCommandLine());
        } catch (OptionException e) {
            assertEquals(ResourceConstants.MISSING_OPTION, e.getResourceKey());
        }
    }

    @Test
    public void testValidate_OptionPresent() throws Exception {
        Option option = new Option("a", "option", true, "Description");

        options.add(option);
        group.setOptions(options);
        group.setMinimum(1);
        group.setMaximum(1);

        commandLine.addOption(option);

        group.validate(new WriteableCommandLine(commandLine));
    }

    @Test
    public void testValidate_AnonymousArgument() throws Exception {
        Option anonymousOption = new Option(null, "anonymous", true, "Description");

        options.add(anonymousOption);
        group.setOptions(options);
        group.setMinimum(1);
        group.setMaximum(1);

        commandLine.addArgument("value");

        group.validate(new WriteableCommandLine(commandLine));
    }

    @Test
    public void testValidate_AnonymousArgumentInvalid() throws Exception {
        Option anonymousOption = new Option(null, "anonymous", false, "Description");

        options.add(anonymousOption);
        group.setOptions(options);
        group.setMinimum(1);
        group.setMaximum(1);

        try {
            group.validate(new WriteableCommandLine());
        } catch (OptionException e) {
            assertEquals(ResourceConstants.MISSING_OPTION, e.getResourceKey());
        }
    }
}
