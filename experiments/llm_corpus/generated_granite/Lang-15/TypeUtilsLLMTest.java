package org.apache.commons.lang3.reflect;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertTrue;

import java.lang.reflect.ParameterizedType;
import java.lang.reflect.Type;
import java.lang.reflect.TypeVariable;
import java.util.HashMap;
import java.util.Map;

import org.apache.commons.lang3.reflect.TypeUtils;
import org.junit.Test;

public class TypeUtilsLLMTest {

    @Test
    public void testIsAssignable() {
        Map<TypeVariable<?>, Type> typeVarAssigns = new HashMap<>();
        typeVarAssigns.put(TypeUtils.wildcardType().getUpperBounds()[0], String.class);
        assertTrue(TypeUtils.isAssignable(String.class, TypeUtils.parameterizedType(List.class, String.class), typeVarAssigns));
        assertFalse(TypeUtils.isAssignable(Integer.class, TypeUtils.parameterizedType(List.class, String.class), typeVarAssigns));
        assertTrue(TypeUtils.isAssignable(null, null, typeVarAssigns));
        assertTrue(TypeUtils.isAssignable(null, Object.class, typeVarAssigns));
        assertFalse(TypeUtils.isAssignable(Object.class, null, typeVarAssigns));
    }
}
