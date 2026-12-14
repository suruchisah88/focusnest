package com.suru.dayplanner;

import android.app.Activity;
import android.content.Intent;
import android.graphics.Color;
import android.os.Bundle;
import android.view.Gravity;
import android.view.View;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.TextView;

public class AppBlockedActivity extends Activity {
    @Override protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        getWindow().setStatusBarColor(Color.rgb(245, 247, 241));
        getWindow().setNavigationBarColor(Color.rgb(245, 247, 241));
        getWindow().getDecorView().setSystemUiVisibility(
            View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR | View.SYSTEM_UI_FLAG_LIGHT_NAVIGATION_BAR);

        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setGravity(Gravity.CENTER);
        root.setPadding(32, 40, 32, 40);
        root.setBackgroundColor(Color.rgb(245, 247, 241));

        TextView mark = new TextView(this);
        mark.setText("✳"); mark.setTextSize(44); mark.setTextColor(Color.rgb(92, 130, 99));
        mark.setGravity(Gravity.CENTER);
        root.addView(mark, new LinearLayout.LayoutParams(-1, -2));

        TextView title = new TextView(this);
        title.setText("Stay with your focus"); title.setTextSize(25);
        title.setTextColor(Color.rgb(38, 55, 45)); title.setGravity(Gravity.CENTER);
        title.setPadding(0, 18, 0, 8);
        root.addView(title, new LinearLayout.LayoutParams(-1, -2));

        TextView body = new TextView(this);
        body.setText("This app is not on your allowed list for this focus session. Return to your planner or end the session.");
        body.setTextSize(15); body.setTextColor(Color.rgb(112, 126, 114));
        body.setGravity(Gravity.CENTER); body.setPadding(0, 0, 0, 28);
        root.addView(body, new LinearLayout.LayoutParams(-1, -2));

        Button back = new Button(this);
        back.setText("Return to Suru Day Planner");
        back.setOnClickListener(v -> openPlanner());
        root.addView(back, new LinearLayout.LayoutParams(-1, -2));

        Button stop = new Button(this);
        stop.setText("End focus session");
        stop.setOnClickListener(v -> {
            getSharedPreferences("SuruFocusPrefs", MODE_PRIVATE).edit()
                .putBoolean("active", false).remove("end_at").apply();
            openPlanner();
        });
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(-1, -2);
        lp.topMargin = 12;
        root.addView(stop, lp);
        setContentView(root);
    }

    private void openPlanner() {
        Intent intent = getPackageManager().getLaunchIntentForPackage(getPackageName());
        if (intent != null) {
            intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_CLEAR_TOP);
            startActivity(intent);
        }
        finish();
    }
}
