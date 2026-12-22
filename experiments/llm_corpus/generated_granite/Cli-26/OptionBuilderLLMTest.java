package org.apache.commons.cli;

import org.junit.Test;
import static org.junit.Assert.*;

public class OptionBuilderLLMTest {

    @Test
    public void testCreate() throws IllegalArgumentException {
        Option option = OptionBuilder.create("o");
        assertEquals("o", option.getOpt());
        assertEquals(null, option.getLongOpt());
        assertEquals(false, option.isRequired());
        assertEquals(false, option.hasOptionalArg());
        assertEquals(1, option.getArgs());
        assertEquals(null, option.getType());
        assertEquals(false, option.hasArg());
        assertEquals(null, option.getValueSeparator());
        assertEquals(null, option.getArgName());
    }

    @Test
    public void testCreateWithLongOpt() throws IllegalArgumentException {
        Option option = OptionBuilder.create("o").withLongOpt("longOpt").create();
        assertEquals("o", option.getOpt());
        assertEquals("longOpt", option.getLongOpt());
        assertEquals(false, option.isRequired());
        assertEquals(false, option.hasOptionalArg());
        assertEquals(1, option.getArgs());
        assertEquals(null, option.getType());
        assertEquals(false, option.hasArg());
        assertEquals(null, option.getValueSeparator());
        assertEquals(null, option.getArgName());
    }

    @Test
    public void testCreateWithDescription() throws IllegalArgumentException {
        Option option = OptionBuilder.create("o").withDescription("description").create();
        assertEquals("o", option.getOpt());
        assertEquals(null, option.getLongOpt());
        assertEquals(false, option.isRequired());
        assertEquals(false, option.hasOptionalArg());
        assertEquals(1, option.getArgs());
        assertEquals(null, option.getType());
        assertEquals(false, option.hasArg());
        assertEquals(null, option.getValueSeparator());
        assertEquals(null, option.getArgName());
        assertEquals("description", option.getDescription());
    }

    @Test
    public void testCreateWithRequired() throws IllegalArgumentException {
        Option option = OptionBuilder.create("o").isRequired().create();
        assertEquals("o", option.getOpt());
        assertEquals(null, option.getLongOpt());
        assertEquals(true, option.isRequired());
        assertEquals(false, option.hasOptionalArg());
        assertEquals(1, option.getArgs());
        assertEquals(null, option.getType());
        assertEquals(false, option.hasArg());
        assertEquals(null, option.getValueSeparator());
        assertEquals(null, option.getArgName());
    }

    @Test
    public void testCreateWithOptionalArg() throws IllegalArgumentException {
        Option option = OptionBuilder.create("o").hasOptionalArg().create();
        assertEquals("o", option.getOpt());
        assertEquals(null, option.getLongOpt());
        assertEquals(false, option.isRequired());
        assertEquals(true, option.hasOptionalArg());
        assertEquals(1, option.getArgs());
        assertEquals(null, option.getType());
        assertEquals(true, option.hasArg());
        assertEquals(null, option.getValueSeparator());
        assertEquals(null, option.getArgName());
    }

    @Test
    public void testCreateWithArgs() throws IllegalArgumentException {
        Option option = OptionBuilder.create("o").withArgs(2).create();
        assertEquals("o", option.getOpt());
        assertEquals(null, option.getLongOpt());
        assertEquals(false, option.isRequired());
        assertEquals(false, option.hasOptionalArg());
        assertEquals(2, option.getArgs());
        assertEquals(null, option.getType());
        assertEquals(false, option.hasArg());
        assertEquals(null, option.getValueSeparator());
        assertEquals(null, option.getArgName());
    }

    @Test
    public void testCreateWithArgsAndDescription() throws IllegalArgumentException {
        Option option = OptionBuilder.create("o").withArgs(2).withDescription("description").create();
        assertEquals("o", option.getOpt());
        assertEquals(null, option.getLongOpt());
        assertEquals(false, option.isRequired());
        assertEquals(false, option.hasOptionalArg());
        assertEquals(2, option.getArgs());
        assertEquals(null, option.getType());
        assertEquals(false, option.hasArg());
        assertEquals(null, option.getValueSeparator());
        assertEquals(null, option.getArgName());
        assertEquals("description", option.getDescription());
    }

    @Test
    public void testCreateWithArgsAndType() throws IllegalArgumentException {
        Option option = OptionBuilder.create("o").withArgs(2).withType(Number.class).create();
        assertEquals("o", option.getOpt());
        assertEquals(null, option.getLongOpt());
        assertEquals(false, option.isRequired());
        assertEquals(false, option.hasOptionalArg());
        assertEquals(2, option.getArgs());
        assertEquals(Number.class, option.getType());
        assertEquals(false, option.hasArg());
        assertEquals(null, option.getValueSeparator());
        assertEquals(null, option.getArgName());
    }

    @Test
    public void testCreateWithArgsAndTypeAndDescription() throws IllegalArgumentException {
        Option option = OptionBuilder.create("o").withArgs(2).withType(Number.class).withDescription("description").create();
        assertEquals("o", option.getOpt());
        assertEquals(null, option.getLongOpt());
        assertEquals(false, option.isRequired());
        assertEquals(false, option.hasOptionalArg());
        assertEquals(2, option.getArgs());
        assertEquals(Number.class, option.getType());
        assertEquals(false, option.hasArg());
        assertEquals(null, option.getValueSeparator());
        assertEquals(null, option.getArgName());
        assertEquals("description", option.getDescription());
    }

    @Test
    public void testCreateWithArgsAndTypeAndValueSeparator() throws IllegalArgumentException {
        Option option = OptionBuilder.create("o").withArgs(2).withType(Number.class).withValueSeparator(',').create();
        assertEquals("o", option.getOpt());
        assertEquals(null, option.getLongOpt());
        assertEquals(false, option.isRequired());
        assertEquals(false, option.hasOptionalArg());
        assertEquals(2, option.getArgs());
        assertEquals(Number.class, option.getType());
        assertEquals(false, option.hasArg());
        assertEquals(',', option.getValueSeparator());
        assertEquals(null, option.getArgName());
    }

    @Test
    public void testCreateWithArgsAndTypeAndValueSeparatorAndDescription() throws IllegalArgumentException {
        Option option = OptionBuilder.create("o").withArgs(2).withType(Number.class).withValueSeparator(',').withDescription("description").create();
        assertEquals("o", option.getOpt());
        assertEquals(null, option.getLongOpt());
        assertEquals(false, option.isRequired());
        assertEquals(false, option.hasOptionalArg());
        assertEquals(2, option.getArgs());
        assertEquals(Number.class, option.getType());
        assertEquals(false, option.hasArg());
        assertEquals(',', option.getValueSeparator());
        assertEquals(null, option.getArgName());
        assertEquals("description", option.getDescription());
    }

    @Test
    public void testCreateWithArgsAndTypeAndValueSeparatorAndArgName() throws IllegalArgumentException {
        Option option = OptionBuilder.create("o").withArgs(2).withType(