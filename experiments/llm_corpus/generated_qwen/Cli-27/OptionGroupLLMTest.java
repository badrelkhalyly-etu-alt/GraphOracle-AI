package org.apache.commons.cli;

import static org.junit.Assert.*;
import org.junit.Before;
import org.junit.Test;

public class OptionGroupLLMTest {

    private OptionGroup optionGroup;
    private Option option1;
    private Option option2;

    @Before
    public void setUp() {
        optionGroup = new OptionGroup();
        option1 = new Option("a", "option1", false, "Description for option1");
        option2 = new Option("b", "option2", false, "Description for option2");
        optionGroup.addOption(option1);
        optionGroup.addOption(option2);
    }

    @Test
    public void testSetSelectedWithValidOption() {
        try {
            optionGroup.setSelected(option1);
            assertEquals("option1 should be selected", "a", optionGroup.getSelected());
        } catch (AlreadySelectedException e) {
            fail("Should not throw AlreadySelectedException when setting a valid option");
        }
    }

    @Test(expected = AlreadySelectedException.class)
    public void testSetSelectedWithSameOptionTwice() throws AlreadySelectedException {
        optionGroup.setSelected(option1);
        optionGroup.setSelected(option1); // This should throw AlreadySelectedException
    }

    @Test(expected = AlreadySelectedException.class)
    public void testSetSelectedWithDifferentOption() throws AlreadySelectedException {
        optionGroup.setSelected(option1);
        optionGroup.setSelected(option2); // This should throw AlreadySelectedException
    }

    @Test
    public void testSetSelectedWithNullOption() {
        try {
            optionGroup.setSelected(null);
            assertNull("Selected option should be null after setting null", optionGroup.getSelected());
        } catch (AlreadySelectedException e) {
            fail("Should not throw AlreadySelectedException when setting null");
        }
    }
}
