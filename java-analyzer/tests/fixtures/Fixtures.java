package fixtures;

public class Fixtures {
    int straight(int a) { int b = a + 1; return b; }

    int ifElse(int x) {
        if (x > 0) { x = 1; } else { x = 2; }
        return x;
    }

    int whileLoop(int n) {
        int s = 0;
        while (n > 0) { s += n; n--; }
        return s;
    }

    int forBreakContinue(int[] a) {
        int s = 0;
        for (int i = 0; i < a.length; i++) {
            if (a[i] < 0) continue;
            if (a[i] > 100) break;
            s += a[i];
        }
        return s;
    }

    int tryCatch(String s) {
        try { return Integer.parseInt(s); }
        catch (NumberFormatException e) { return -1; }
    }

    int sw(int k) {
        switch (k) {
            case 1: return 10;
            case 2:
            case 3: k++; break;
            default: k = 0;
        }
        return k;
    }

    void thrower(Object o) {
        if (o == null) throw new IllegalArgumentException("null");
    }

    boolean shortCircuit(int a, int b) { return a > 0 && b > 0 || a == b; }

    int doWhile(int n) { do { n--; } while (n > 0); return n; }
}
