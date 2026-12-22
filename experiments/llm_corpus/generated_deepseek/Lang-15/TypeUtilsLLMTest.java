package org.apache.commons.lang3.reflect;

import org.junit.Test;
import static org.junit.Assert.*;
import java.lang.reflect.*;
import java.util.HashMap;
import java.util.Map;

public class TypeUtilsLLMTest {

    @Test
    public void testIsAssignable_nullType() {
        assertTrue(TypeUtils.isAssignable(null, new MockParameterizedType(), new HashMap<>()));
    }

    @Test
    public void testIsAssignable_nullToParameterizedType() {
        assertFalse(TypeUtils.isAssignable(new MockType(), null, new HashMap<>()));
    }

    @Test
    public void testIsAssignable_sameType() {
        assertTrue(TypeUtils.isAssignable(new MockType(), new MockParameterizedType(), new HashMap<>()));
    }

    @Test
    public void testIsAssignable_nullFromTypeVarAssigns() {
        MockParameterizedType toType = new MockParameterizedType();
        toType.setRawType(MockType.class);
        assertFalse(TypeUtils.isAssignable(new MockType(), toType, null));
    }

    @Test
    public void testIsAssignable_emptyFromTypeVarAssigns() {
        MockParameterizedType toType = new MockParameterizedType();
        toType.setRawType(MockType.class);
        assertTrue(TypeUtils.isAssignable(new MockType(), toType, new HashMap<>()));
    }

    @Test
    public void testIsAssignable_nonEmptyFromTypeVarAssigns() {
        MockParameterizedType toType = new MockParameterizedType();
        toType.setRawType(MockType.class);
        Map<TypeVariable<?>, Type> fromTypeVarAssigns = new HashMap<>();
        fromTypeVarAssigns.put(new MockTypeVariable(), new MockType());
        assertTrue(TypeUtils.isAssignable(new MockType(), toType, fromTypeVarAssigns));
    }

    @Test
    public void testIsAssignable_nonAssignableType() {
        MockParameterizedType toType = new MockParameterizedType();
        toType.setRawType(MockType.class);
        Map<TypeVariable<?>, Type> fromTypeVarAssigns = new HashMap<>();
        fromTypeVarAssigns.put(new MockTypeVariable(), new MockType());
        assertFalse(TypeUtils.isAssignable(new MockType(), toType, fromTypeVarAssigns));
    }
}
