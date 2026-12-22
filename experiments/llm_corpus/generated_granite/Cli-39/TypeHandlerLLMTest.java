package org.apache.commons.cli;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertNotNull;
import static org.junit.Assert.assertNull;
import static org.junit.Assert.assertTrue;
import static org.junit.Assert.fail;

import java.io.File;
import java.net.URL;
import java.util.Date;
import java.util.List;

import org.apache.commons.cli.ParseException;
import org.apache.commons.cli.TypeHandler;
import org.junit.Test;

public class TypeHandlerLLMTest {

    @Test
    public void testCreateValue_String_Class() {
        final String value = "foo";
        final Class<?> clazz = String.class;
        final Object result = TypeHandler.createValue(value, clazz);
        assertEquals(value, result);
    }

    @Test
    public void testCreateValue_String_Class_ObjectValue() {
        final String value = "foo";
        final Class<?> clazz = Object.class;
        final Object result = TypeHandler.createValue(value, clazz);
        assertEquals(value, result);
    }

    @Test
    public void testCreateValue_String_Class_NumberValue() {
        final String value = "123";
        final Class<?> clazz = Number.class;
        final Object result = TypeHandler.createValue(value, clazz);
        assertTrue(result instanceof Long);
        assertEquals(123L, result);
    }

    @Test
    public void testCreateValue_String_Class_DateValue() {
        final String value = "2018-01-01";
        final Class<?> clazz = Date.class;
        final Object result = TypeHandler.createValue(value, clazz);
        assertTrue(result instanceof Date);
        assertEquals(1514764800000L, ((Date) result).getTime());
    }

    @Test
    public void testCreateValue_String_Class_ClassValue() {
        final String value = "java.lang.String";
        final Class<?> clazz = Class.class;
        final Object result = TypeHandler.createValue(value, clazz);
        assertTrue(result instanceof Class);
        assertEquals(String.class, result);
    }

    @Test
    public void testCreateValue_String_Class_FileValue() {
        final String value = "/path/to/file";
        final Class<?> clazz = File.class;
        final Object result = TypeHandler.createValue(value, clazz);
        assertTrue(result instanceof File);
        assertEquals("/path/to/file", result.toString());
    }

    @Test
    public void testCreateValue_String_Class_ExistingFileValue() {
        final String value = "/path/to/file";
        final Class<?> clazz = File.class;
        final Object result = TypeHandler.createValue(value, clazz);
        assertTrue(result instanceof File);
        assertEquals("/path/to/file", result.toString());
    }

    @Test
    public void testCreateValue_String_Class_FilesValue() {
        final String value = "/path/to/file1;/path/to/file2";
        final Class<?> clazz = File.class;
        final Object result = TypeHandler.createValue(value, clazz);
        assertTrue(result instanceof List);
        final List<?> list = (List<?>) result;
        assertEquals(2, list.size());
        assertEquals("/path/to/file1", list.get(0).toString());
        assertEquals("/path/to/file2", list.get(1).toString());
    }

    @Test
    public void testCreateValue_String_Class_UrlValue() {
        final String value = "https://example.com";
        final Class<?> clazz = URL.class;
        final Object result = TypeHandler.createValue(value, clazz);
        assertTrue(result instanceof URL);
        assertEquals("https://example.com", result.toString());
    }

    @Test
    public void testCreateValue_String_Class_InvalidValue() {
        final String value = "foo";
        final Class<?> clazz = Integer.class;
        try {
            TypeHandler.createValue(value, clazz);
            fail("Expected ParseException");
        } catch (final ParseException e) {
            // expected
        }
    }

    @Test
    public void testCreateValue_String_Class_Null() {
        final String value = null;
        final Class<?> clazz = String.class;
        final Object result = TypeHandler.createValue(value, clazz);
        assertNull(result);
    }

    @Test
    public void testCreateValue_String_Class_NullClass() {
        final String value = "foo";
        final Class<?> clazz = null;
        try {
            TypeHandler.createValue(value, clazz);
            fail("Expected NullPointerException");
        } catch (final NullPointerException e) {
            // expected
        }
    }
}
