package org.graphoracle;

import java.io.FileWriter;
import java.io.IOException;
import java.lang.reflect.Method;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * Soft-assertion recorder injected by the GraphOracle-AI instrumenter.
 * Each assertion statement S with identifier ID is rewritten to
 *   { GORec.begin("ID"); try { S GORec.ok(); } catch (Throwable t) { GORec.ko(t); } }
 * so that every assertion (and every candidate-oracle variant) of a test method is
 * evaluated independently and in the same execution context.
 * Outcomes: P (passed), F (AssertionError), E (other Throwable inside the statement).
 * For failures, the observed actual value is recovered from ComparisonFailure#getActual()
 * or from the standard "expected:<..> but was:<..>" message.
 */
public final class GORec {
    private static final Map<String, List<String[]>> REC = new LinkedHashMap<>();
    private static String current = null;

    private GORec() {}

    public static synchronized void begin(String id) { current = id; }

    public static synchronized void ok() { put("P", "", ""); }

    public static synchronized void ko(Throwable t) {
        if (t instanceof AssertionError) {
            put("F", actualOf(t), safe(t.getMessage()));
        } else {
            put("E", t.getClass().getName(), safe(t.getMessage()));
        }
    }

    private static String actualOf(Throwable t) {
        try {
            Method m = t.getClass().getMethod("getActual");
            Object v = m.invoke(t);
            if (v != null) return "S:" + v;
        } catch (Exception ignored) { }
        String msg = t.getMessage();
        if (msg != null) {
            int i = msg.lastIndexOf("but was:<");
            if (i >= 0 && msg.endsWith(">")) return "V:" + msg.substring(i + 9, msg.length() - 1);
        }
        return "";
    }

    private static String safe(String s) {
        if (s == null) return "";
        return s.length() > 400 ? s.substring(0, 400) : s;
    }

    private static void put(String outcome, String actual, String msg) {
        if (current == null) return;
        REC.computeIfAbsent(current, k -> new ArrayList<>()).add(new String[]{outcome, actual, msg});
        current = null;
    }

    static synchronized void reset() { REC.clear(); current = null; }

    static synchronized void dump(String testId, String status, String path) throws IOException {
        try (FileWriter w = new FileWriter(path, true)) {
            StringBuilder sb = new StringBuilder();
            sb.append("{\"test\":").append(q(testId)).append(",\"status\":").append(q(status)).append(",\"asserts\":{");
            boolean first = true;
            for (Map.Entry<String, List<String[]>> e : REC.entrySet()) {
                if (!first) sb.append(',');
                first = false;
                sb.append(q(e.getKey())).append(":[");
                boolean f2 = true;
                for (String[] r : e.getValue()) {
                    if (!f2) sb.append(',');
                    f2 = false;
                    sb.append('[').append(q(r[0])).append(',').append(q(r[1])).append(',').append(q(r[2])).append(']');
                }
                sb.append(']');
            }
            sb.append("}}\n");
            w.write(sb.toString());
        }
    }

    static String q(String s) {
        StringBuilder b = new StringBuilder("\"");
        for (char c : s.toCharArray()) {
            switch (c) {
                case '"': b.append("\\\""); break;
                case '\\': b.append("\\\\"); break;
                case '\n': b.append("\\n"); break;
                case '\r': b.append("\\r"); break;
                case '\t': b.append("\\t"); break;
                default:
                    if (c < 0x20 || c > 0x7e) b.append(String.format("\\u%04x", (int) c)); else b.append(c);
            }
        }
        return b.append('"').toString();
    }
}
