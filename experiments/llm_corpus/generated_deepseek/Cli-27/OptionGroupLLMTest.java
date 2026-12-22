package org.apache.commons.cli;

import org.junit.Test;
import static org.junit.Assert.*;

public class OptionGroupLLMTest {

    @Test
    public void testSetSelected_NullOption() {
        OptionGroup optionGroup = new OptionGroup();
        optionGroup.setSelected(null);
        assertNull(optionGroup.getSelected());
    }

    @Test
    public void testSetSelected_FirstOption() {
        OptionGroup optionGroup = new OptionGroup();
        Option option = new Option("o", "option");
        optionGroup.setSelected(option);
        assertEquals("o", optionGroup.getSelected());
    }

    @Test
    public void testSetSelected_SameOption() {
        OptionGroup optionGroup = new OptionGroup();
        Option option = new Option("o", "option");
        optionGroup.setSelected(option);
        optionGroup.setSelected(option);
        assertEquals("o", optionGroup.getSelected());
    }

    @Test(expected = AlreadySelectedException.class)
    public void testSetSelected_DifferentOption() {
        OptionGroup optionGroup = new OptionGroup();
        Option option1 = new Option("o1", "option1");
        Option option2 = new Option("o2", "option2");
        optionGroup.setSelected(option1);
        optionGroup.setSelected(option2);
    }
}
