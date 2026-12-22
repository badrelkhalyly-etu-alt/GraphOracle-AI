package org.apache.commons.cli;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertNotNull;
import static org.junit.Assert.assertNull;
import static org.junit.Assert.assertTrue;
import static org.junit.Assert.fail;

import java.io.File;
import java.net.URL;
import java.util.Date;

import org.junit.Test;

public class TypeHandlerLLMTest {

    @Test
    public void testCreateValue_String() {
        final String str = "Hello World";
        final String result = TypeHandler.createValue(str, String.class);
        assertEquals(str, result);
    }

    @Test
    public void testCreateValue_Object() {
        final String str = "Hello World";
        final Object result = TypeHandler.createValue(str, Object.class);
        assertEquals(str, result);
    }

    @Test
    public void testCreateValue_Number() {
        final String str = "123456789";
        final Number result = TypeHandler.createValue(str, Number.class);
        assertEquals(Long.valueOf(str), result);
    }

    @Test
    public void testCreateValue_Date() {
        final String str = "2022-01-01";
        final Date result = TypeHandler.createValue(str, Date.class);
        assertEquals("2022-01-01", result.toString());
    }

    @Test
    public void testCreateValue_Class() {
        final String str = "java.lang.String";
        final Class<?> result = TypeHandler.createValue(str, Class.class);
        assertEquals(String.class, result);
    }

    @Test
    public void testCreateValue_File() {
        final String str = "test.txt";
        final File result = TypeHandler.createValue(str, File.class);
        assertEquals("test.txt", result.getName());
    }

    @Test
    public void testCreateValue_ExistingFile() {
        final String str = "test.txt";
        final File result = TypeHandler.createValue(str, File.class);
        assertTrue(result.exists());
    }

    @Test
    public void testCreateValue_Files() {
        final String str = "test1.txt,test2.txt";
        final File[] result = TypeHandler.createValue(str, File[].class);
        assertEquals(2, result.length);
        assertEquals("test1.txt", result[0].getName());
        assertEquals("test2.txt", result[1].getName());
    }

    @Test
    public void testCreateValue_URL() {
        final String str = "https://example.com";
        final URL result = TypeHandler.createValue(str, URL.class);
        assertEquals("https://example.com", result.toString());
    }

    @Test
    public void testCreateValue_InvalidType() {
        try {
            TypeHandler.createValue("Hello World", Integer.class);
            fail("Expected ParseException");
        } catch (final ParseException e) {
            // Expected
        }
    }

    @Test
    public void testCreateValue_NullType() {
        final String str = "Hello World";
        final Object result = TypeHandler.createValue(str, null);
        assertNull(result);
    }
}
