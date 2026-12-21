package org.graphoracle;

import org.junit.runner.JUnitCore;
import org.junit.runner.Request;
import org.junit.runner.Result;
import org.junit.runner.notification.Failure;

/** Runs Class#method pairs one by one and dumps per-assertion records (JSON lines). */
public final class GORunner {
    public static void main(String[] args) throws Exception {
        String out = args[0];
        for (int i = 1; i < args.length; i++) {
            String[] cm = args[i].split("::");
            GORec.reset();
            String status;
            try {
                Class<?> c = Class.forName(cm[0]);
                Result r = new JUnitCore().run(Request.method(c, cm[1]));
                if (r.getRunCount() == 0) status = "NOT_RUN";
                else if (r.wasSuccessful()) status = "PASS";
                else {
                    Failure f = r.getFailures().get(0);
                    Throwable t = f.getException();
                    status = (t instanceof AssertionError ? "FAIL:" : "ERROR:") + t.getClass().getName();
                }
            } catch (Throwable t) {
                status = "ERROR:" + t.getClass().getName();
            }
            GORec.dump(args[i], status, out);
        }
        System.exit(0);
    }
}
