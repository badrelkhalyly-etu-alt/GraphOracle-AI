package com.smartbank.tools.graphoracle;

import java.util.Collection;
import java.util.Map;

/** Minimal JSON writer (no third-party dependency in the plugin). */
final class Json {
    private Json() { }

    static String write(Object o) {
        StringBuilder b = new StringBuilder();
        write(o, b, 0);
        return b.append('\n').toString();
    }

    private static void write(Object o, StringBuilder b, int ind) {
        if (o == null) {
            b.append("null");
        } else if (o instanceof Map<?, ?> m) {
            b.append("{");
            int i = 0;
            for (Map.Entry<?, ?> e : m.entrySet()) {
                b.append(i++ > 0 ? "," : "").append('\n').append("  ".repeat(ind + 1));
                str(String.valueOf(e.getKey()), b);
                b.append(": ");
                write(e.getValue(), b, ind + 1);
            }
            b.append(m.isEmpty() ? "}" : "\n" + "  ".repeat(ind) + "}");
        } else if (o instanceof Collection<?> c) {
            b.append("[");
            int i = 0;
            for (Object x : c) {
                b.append(i++ > 0 ? "," : "").append('\n').append("  ".repeat(ind + 1));
                write(x, b, ind + 1);
            }
            b.append(c.isEmpty() ? "]" : "\n" + "  ".repeat(ind) + "]");
        } else if (o instanceof Number || o instanceof Boolean) {
            b.append(o);
        } else {
            str(String.valueOf(o), b);
        }
    }

    private static void str(String s, StringBuilder b) {
        b.append('"');
        for (char c : s.toCharArray()) {
            switch (c) {
                case '"' -> b.append("\\\"");
                case '\\' -> b.append("\\\\");
                case '\n' -> b.append("\\n");
                case '\r' -> b.append("\\r");
                case '\t' -> b.append("\\t");
                default -> {
                    if (c < 0x20) {
                        b.append(String.format("\\u%04x", (int) c));
                    } else {
                        b.append(c);
                    }
                }
            }
        }
        b.append('"');
    }
}
