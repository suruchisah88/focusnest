from pathlib import Path
import sys
root=Path(sys.argv[1]); java=root/'android/app/src/main/java/com/suru/dayplanner'
java.mkdir(parents=True,exist_ok=True)
for name in ('ReminderSchedulerPlugin.java','ReminderAlarmReceiver.java','ReminderBootReceiver.java'):
    (java/name).write_text((Path(__file__).parent/name).read_text(encoding='utf-8'),encoding='utf-8')
main=java/'MainActivity.java'
main.write_text('''package com.suru.dayplanner;
import android.os.Bundle;
import com.getcapacitor.BridgeActivity;
public class MainActivity extends BridgeActivity {
 @Override public void onCreate(Bundle savedInstanceState) {
  registerPlugin(AppLauncherPlugin.class);
  registerPlugin(ReminderSchedulerPlugin.class);
  super.onCreate(savedInstanceState);
 }
}
''',encoding='utf-8')
manifest=root/'android/app/src/main/AndroidManifest.xml'; s=manifest.read_text(encoding='utf-8')
permissions='''\n    <uses-permission android:name="android.permission.POST_NOTIFICATIONS" />
    <uses-permission android:name="android.permission.RECEIVE_BOOT_COMPLETED" />
    <uses-permission android:name="android.permission.SCHEDULE_EXACT_ALARM" />\n'''
if 'android.permission.POST_NOTIFICATIONS' not in s: s=s.replace('<application',permissions+'\n    <application',1)
receivers='''\n        <receiver android:name="com.suru.dayplanner.ReminderAlarmReceiver" android:enabled="true" android:exported="false" />
        <receiver android:name="com.suru.dayplanner.ReminderBootReceiver" android:enabled="true" android:exported="false">
            <intent-filter>
                <action android:name="android.intent.action.BOOT_COMPLETED" />
                <action android:name="android.intent.action.MY_PACKAGE_REPLACED" />
            </intent-filter>
        </receiver>
'''
if 'ReminderBootReceiver' not in s: s=s.replace('</application>',receivers+'    </application>',1)
manifest.write_text(s,encoding='utf-8')
