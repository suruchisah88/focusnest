package com.suru.dayplanner;

import android.content.ComponentName;
import android.content.Context;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.content.pm.ResolveInfo;
import android.provider.Settings;
import android.text.TextUtils;
import com.getcapacitor.JSArray;
import com.getcapacitor.JSObject;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;
import java.util.Collections;
import java.util.Comparator;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

@CapacitorPlugin(name = "AppLauncher")
public class AppLauncherPlugin extends Plugin {
    private static final String PREFS = "SuruFocusPrefs";

    @PluginMethod
    public void listApps(PluginCall call) {
        try {
            PackageManager pm = getContext().getPackageManager();
            Intent query = new Intent(Intent.ACTION_MAIN, null);
            query.addCategory(Intent.CATEGORY_LAUNCHER);
            List<ResolveInfo> matches = pm.queryIntentActivities(query, 0);
            Collections.sort(matches, new Comparator<ResolveInfo>() {
                @Override public int compare(ResolveInfo a, ResolveInfo b) {
                    return String.valueOf(a.loadLabel(pm)).compareToIgnoreCase(String.valueOf(b.loadLabel(pm)));
                }
            });
            JSArray apps = new JSArray();
            Set<String> seen = new HashSet<>();
            for (ResolveInfo info : matches) {
                String pkg = info.activityInfo.packageName;
                if (pkg == null || pkg.equals(getContext().getPackageName()) || !seen.add(pkg)) continue;
                JSObject item = new JSObject();
                item.put("packageName", pkg);
                item.put("name", String.valueOf(info.loadLabel(pm)));
                apps.put(item);
            }
            JSObject result = new JSObject();
            result.put("apps", apps);
            call.resolve(result);
        } catch (Exception e) {
            call.reject("Could not read installed apps: " + e.getMessage());
        }
    }

    @PluginMethod
    public void launch(PluginCall call) {
        String packageName = call.getString("packageName");
        if (packageName == null || packageName.trim().isEmpty()) {
            call.reject("Choose an app first.");
            return;
        }
        try {
            Intent launchIntent = getContext().getPackageManager().getLaunchIntentForPackage(packageName);
            if (launchIntent == null) {
                call.reject("This app is not installed or cannot be opened.");
                return;
            }
            launchIntent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
            getContext().startActivity(launchIntent);
            JSObject result = new JSObject();
            result.put("opened", true);
            call.resolve(result);
        } catch (Exception e) {
            call.reject("Could not open this app: " + e.getMessage());
        }
    }

    @PluginMethod
    public void getFocusStatus(PluginCall call) {
        JSObject result = new JSObject();
        result.put("accessibilityEnabled", isBlockerEnabled());
        result.put("active", getContext().getSharedPreferences(PREFS, Context.MODE_PRIVATE).getBoolean("active", false));
        call.resolve(result);
    }

    @PluginMethod
    public void openAccessibilitySettings(PluginCall call) {
        try {
            Intent intent = new Intent(Settings.ACTION_ACCESSIBILITY_SETTINGS);
            intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
            getContext().startActivity(intent);
            call.resolve();
        } catch (Exception e) {
            call.reject("Could not open Accessibility settings: " + e.getMessage());
        }
    }

    @PluginMethod
    public void startFocus(PluginCall call) {
        if (!isBlockerEnabled()) {
            call.reject("Enable Suru Day Planner in Android Accessibility settings first.");
            return;
        }
        JSArray packages = call.getArray("allowedPackages");
        if (packages == null || packages.length() == 0) {
            call.reject("Choose at least one allowed app.");
            return;
        }
        try {
            Set<String> allowed = new HashSet<>();
            for (int i = 0; i < packages.length(); i++) {
                String value = packages.optString(i, "");
                if (!TextUtils.isEmpty(value)) allowed.add(value);
            }
            long endAt = call.getData().optLong("endAt", 0L);
            if (endAt <= System.currentTimeMillis()) {
                call.reject("Choose a valid focus duration.");
                return;
            }
            getContext().getSharedPreferences(PREFS, Context.MODE_PRIVATE).edit()
                .putStringSet("allowed_packages", allowed)
                .putLong("end_at", endAt)
                .putBoolean("active", true)
                .apply();
            JSObject result = new JSObject();
            result.put("active", true);
            call.resolve(result);
        } catch (Exception e) {
            call.reject("Could not start focus protection: " + e.getMessage());
        }
    }

    @PluginMethod
    public void stopFocus(PluginCall call) {
        getContext().getSharedPreferences(PREFS, Context.MODE_PRIVATE).edit()
            .putBoolean("active", false).remove("end_at").apply();
        call.resolve();
    }

    private boolean isBlockerEnabled() {
        String enabled = Settings.Secure.getString(
            getContext().getContentResolver(), Settings.Secure.ENABLED_ACCESSIBILITY_SERVICES);
        if (TextUtils.isEmpty(enabled)) return false;
        String component = new ComponentName(getContext(), AppBlockerAccessibilityService.class).flattenToString();
        TextUtils.SimpleStringSplitter splitter = new TextUtils.SimpleStringSplitter(':');
        splitter.setString(enabled);
        while (splitter.hasNext()) {
            if (component.equalsIgnoreCase(splitter.next())) return true;
        }
        return false;
    }
}
