package com.suru.dayplanner;

import android.accessibilityservice.AccessibilityService;
import android.content.Context;
import android.content.Intent;
import android.view.accessibility.AccessibilityEvent;
import java.util.Set;

public class AppBlockerAccessibilityService extends AccessibilityService {
    private static final String PREFS = "SuruFocusPrefs";
    private long lastBlockedAt = 0L;
    private String lastBlockedPackage = "";

    @Override public void onAccessibilityEvent(AccessibilityEvent event) {
        if (event == null || event.getEventType() != AccessibilityEvent.TYPE_WINDOW_STATE_CHANGED) return;
        String pkg = event.getPackageName() == null ? "" : event.getPackageName().toString();
        if (pkg.isEmpty() || pkg.equals(getPackageName()) || isEssentialPackage(pkg)) return;

        android.content.SharedPreferences prefs = getSharedPreferences(PREFS, Context.MODE_PRIVATE);
        if (!prefs.getBoolean("active", false)) return;
        long endAt = prefs.getLong("end_at", 0L);
        if (endAt <= System.currentTimeMillis()) {
            prefs.edit().putBoolean("active", false).remove("end_at").apply();
            return;
        }
        Set<String> allowed = prefs.getStringSet("allowed_packages", null);
        if (allowed != null && allowed.contains(pkg)) return;

        long now = System.currentTimeMillis();
        if (pkg.equals(lastBlockedPackage) && now - lastBlockedAt < 1800L) return;
        lastBlockedPackage = pkg;
        lastBlockedAt = now;
        Intent block = new Intent(this, AppBlockedActivity.class);
        block.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_CLEAR_TOP | Intent.FLAG_ACTIVITY_SINGLE_TOP);
        block.putExtra("blocked_package", pkg);
        try { startActivity(block); } catch (Exception ignored) { }
    }

    private boolean isEssentialPackage(String pkg) {
        return pkg.equals("com.android.systemui") ||
            pkg.equals("com.android.settings") ||
            pkg.equals("com.android.phone") ||
            pkg.equals("com.android.incallui") ||
            pkg.equals("com.android.dialer") ||
            pkg.equals("com.google.android.dialer") ||
            pkg.equals("com.android.permissioncontroller") ||
            pkg.equals("com.google.android.permissioncontroller") ||
            pkg.equals("com.google.android.packageinstaller") ||
            pkg.toLowerCase().contains("emergency");
    }

    @Override public void onInterrupt() { }
}
