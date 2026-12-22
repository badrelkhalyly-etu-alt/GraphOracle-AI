package org.apache.commons.lang3.reflect;

import java.lang.reflect.ParameterizedType;
import java.lang.reflect.Type;
import java.lang.reflect.WildcardType;
import java.util.HashMap;
import java.util.Map;

import org.junit.Assert;
import org.junit.Test;

public class TypeUtilsLLMTest {

    @Test
    public void testIsAssignableFrom_NullTypes() {
        Assert.assertTrue(TypeUtils.isAssignable(null, null, new HashMap<>()));
    }

    @Test
    public void testIsAssignableFrom_SameType() {
        ParameterizedType type = createParameterizedType(String.class);
        Assert.assertTrue(TypeUtils.isAssignable(type, type, new HashMap<>()));
    }

    @Test
    public void testIsAssignableFrom_CompatibleTypes() {
        ParameterizedType stringListType = createParameterizedType(List.class, String.class);
        ParameterizedType objectListType = createParameterizedType(List.class, Object.class);
        Assert.assertTrue(TypeUtils.isAssignable(stringListType, objectListType, new HashMap<>()));
    }

    @Test
    public void testIsAssignableFrom_IncompatibleTypes() {
        ParameterizedType stringListType = createParameterizedType(List.class, String.class);
        ParameterizedType integerListType = createParameterizedType(List.class, Integer.class);
        Assert.assertFalse(TypeUtils.isAssignable(stringListType, integerListType, new HashMap<>()));
    }

    @Test
    public void testIsAssignableFrom_WildcardType() {
        ParameterizedType stringListType = createParameterizedType(List.class, String.class);
        ParameterizedType listTypeWithWildcard = createParameterizedType(List.class, new WildcardTypeImpl(new Type[]{Object.class}, new Type[0]));
        Assert.assertTrue(TypeUtils.isAssignable(stringListType, listTypeWithWildcard, new HashMap<>()));
    }

    @Test
    public void testIsAssignableFrom_TypeVariables() {
        ParameterizedType stringListType = createParameterizedType(List.class, String.class);
        ParameterizedType numberListType = createParameterizedType(List.class, Number.class);
        Assert.assertTrue(TypeUtils.isAssignable(stringListType, numberListType, new HashMap<>()));
    }

    @Test
    public void testIsAssignableFrom_NoTypeArguments() {
        ParameterizedType rawStringType = createParameterizedType(String.class);
        ParameterizedType rawListType = createParameterizedType(List.class);
        Assert.assertTrue(TypeUtils.isAssignable(rawStringType, rawListType, new HashMap<>()));
    }

    private ParameterizedType createParameterizedType(Class<?> rawType, Type... actualTypeArguments) {
        return new ParameterizedTypeImpl(new Type[]{rawType}, actualTypeArguments);
    }

    private static class ParameterizedTypeImpl implements ParameterizedType {
        private final Type[] actualTypeArguments;
        private final Type rawType;

        public ParameterizedTypeImpl(Type rawType, Type[] actualTypeArguments) {
            this.rawType = rawType;
            this.actualTypeArguments = actualTypeArguments;
        }

        @Override
        public Type[] getActualTypeArguments() {
            return actualTypeArguments;
        }

        @Override
        public Type getRawType() {
            return rawType;
        }

        @Override
        public Type getOwnerType() {
            return null;
        }

        @Override
        public boolean equals(Object o) {
            if (this == o) return true;
            if (!(o instanceof ParameterizedType)) return false;
            ParameterizedType that = (ParameterizedType) o;
            return rawType.equals(that.getRawType())
                    && java.util.Arrays.equals(actualTypeArguments, that.getActualTypeArguments());
        }

        @Override
        public int hashCode() {
            int result = rawType.hashCode();
            result = 31 * result + java.util.Arrays.hashCode(actualTypeArguments);
            return result;
        }
    }

    private static class WildcardTypeImpl implements WildcardType {
        private final Type[] upperBounds;
        private final Type[] lowerBounds;

        public WildcardTypeImpl(Type[] upperBounds, Type[] lowerBounds) {
            this.upperBounds = upperBounds;
            this.lowerBounds = lowerBounds;
        }

        @Override
        public Type[] getUpperBounds() {
            return upperBounds;
        }

        @Override
        public Type[] getLowerBounds() {
            return lowerBounds;
        }

        @Override
        public boolean equals(Object o) {
            if (this == o) return true;
            if (!(o instanceof WildcardType)) return false;
            WildcardType that = (WildcardType) o;
            return java.util.Arrays.equals(upperBounds, that.getUpperBounds())
                    && java.util.Arrays.equals(lowerBounds, that.getLowerBounds());
        }

        @Override
        public int hashCode() {
            int result = java.util.Arrays.hashCode(upperBounds);
            result = 31 * result + java.util.Arrays.hashCode(lowerBounds);
            return result;
        }
    }
}
