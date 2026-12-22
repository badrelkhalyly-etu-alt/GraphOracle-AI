package org.apache.commons.cli;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertTrue;
import static org.junit.Assert.fail;

import java.util.Arrays;
import java.util.Iterator;
import java.util.List;

import org.apache.commons.cli.Option;
import org.apache.commons.cli.Options;
import org.apache.commons.cli.PosixParser;
import org.junit.Test;

public class PosixParserLLMTest {

    @Test
    public void testFlatten() {
        Options options = new Options();
        options.addOption(Option.builder("a").longOpt("alpha").hasArg().build());
        options.addOption(Option.builder("b").longOpt("beta").hasArg().build());
        options.addOption(Option.builder("c").longOpt("charlie").hasArg().build());
        options.addOption(Option.builder("d").longOpt("delta").hasArg().build());
        options.addOption(Option.builder("e").longOpt("echo").hasArg().build());
        options.addOption(Option.builder("f").longOpt("foxtrot").hasArg().build());
        options.addOption(Option.builder("g").longOpt("golf").hasArg().build());
        options.addOption(Option.builder("h").longOpt("hotel").hasArg().build());
        options.addOption(Option.builder("i").longOpt("india").hasArg().build());
        options.addOption(Option.builder("j").longOpt("juliet").hasArg().build());
        options.addOption(Option.builder("k").longOpt("kilo").hasArg().build());
        options.addOption(Option.builder("l").longOpt("lima").hasArg().build());
        options.addOption(Option.builder("m").longOpt("mike").hasArg().build());
        options.addOption(Option.builder("n").longOpt("november").hasArg().build());
        options.addOption(Option.builder("o").longOpt("oscar").hasArg().build());
        options.addOption(Option.builder("p").longOpt("papa").hasArg().build());
        options.addOption(Option.builder("q").longOpt("quebec").hasArg().build());
        options.addOption(Option.builder("r").longOpt("romeo").hasArg().build());
        options.addOption(Option.builder("s").longOpt("sierra").hasArg().build());
        options.addOption(Option.builder("t").longOpt("tango").hasArg().build());
        options.addOption(Option.builder("u").longOpt("uniform").hasArg().build());
        options.addOption(Option.builder("v").longOpt("victor").hasArg().build());
        options.addOption(Option.builder("w").longOpt("whiskey").hasArg().build());
        options.addOption(Option.builder("x").longOpt("xray").hasArg().build());
        options.addOption(Option.builder("y").longOpt("yankee").hasArg().build());
        options.addOption(Option.builder("z").longOpt("zulu").hasArg().build());

        PosixParser parser = new PosixParser();
        String[] arguments = {"--alpha", "a1", "--bravo", "b2", "--charlie", "c3", "--delta", "d4", "--echo", "e5", "--foxtrot", "f6", "--golf", "g7", "--hotel", "h8", "--india", "i9", "--juliet", "j10", "--kilo", "k11", "--lima", "l12", "--mike", "m13", "--november", "n14", "--oscar", "o15", "--papa", "p16", "--quebec", "q17", "--romeo", "r18", "--sierra", "s19", "--tango", "t20", "--uniform", "u21", "--victor", "v22", "--whiskey", "w23", "--xray", "x24", "--yankee", "y25", "--zulu", "z26"};
        String[] expected = {"--alpha", "a1", "--bravo", "b2", "--charlie", "c3", "--delta", "d4", "--echo", "e5", "--foxtrot", "f6", "--golf", "g7", "--hotel", "h8", "--india", "i9", "--juliet", "j10", "--kilo", "k11", "--lima", "l12", "--mike", "m13", "--november", "n14", "--oscar", "o15", "--papa", "p16", "--quebec", "q17", "--romeo", "r18", "--sierra", "s19", "--tango", "t20", "--uniform", "u21", "--victor", "v22", "--whiskey", "w23", "--xray", "x24", "--yankee", "y25", "--zulu", "z26"};
        String[] result = parser.flatten(options, arguments, false);
        assertArrayEquals(expected, result);
    }

    @Test
    public void testFlattenStopAtNonOption() {
        Options options = new Options();
        options.addOption(Option.builder("a").longOpt("alpha").hasArg().build());
        options.addOption(Option.builder("b").longOpt("beta").hasArg().build());
        options.addOption(Option.builder("c").longOpt("charlie").hasArg().build());
        options.addOption(Option.builder("d").longOpt("delta").hasArg().build());
        options.addOption(Option.builder("e").longOpt("echo").hasArg().build());
        options.addOption(Option.builder("f").longOpt("foxtrot").hasArg().build());
        options.addOption(Option.builder("g").longOpt("golf").hasArg().build());
        options.addOption(Option.builder("h").longOpt("hotel").hasArg().build());
        options.addOption(Option.builder("i").longOpt("india").hasArg().build());
        options.addOption(Option.builder("j").longOpt("juliet").hasArg().build());
        options.addOption(Option.builder("k").longOpt("kilo").hasArg().build());
        options.addOption(Option.builder("l").longOpt("lima").hasArg().build());
        options.addOption(Option.builder("m").longOpt("mike").hasArg().build());
        options