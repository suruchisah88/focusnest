package com.suru.dayplanner;
import android.Manifest;
import android.app.AlarmManager;
import android.app.PendingIntent;
import android.content.Context;
import android.content.Intent;
import android.os.Build;
import com.getcapacitor.JSObject;
import com.getcapacitor.PermissionState;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;
import com.getcapacitor.annotation.Permission;
import com.getcapacitor.annotation.PermissionCallback;

@CapacitorPlugin(name="ReminderScheduler", permissions={@Permission(alias="notifications", strings={Manifest.permission.POST_NOTIFICATIONS})})
public class ReminderSchedulerPlugin extends Plugin {
 @PluginMethod public void requestNotificationPermission(PluginCall call) {
  if(Build.VERSION.SDK_INT<33 || getPermissionState("notifications")==PermissionState.GRANTED){JSObject r=new JSObject();r.put("granted",true);call.resolve(r);return;}
  requestPermissionForAlias("notifications",call,"notificationPermissionCallback");
 }
 @PermissionCallback private void notificationPermissionCallback(PluginCall call){JSObject r=new JSObject();r.put("granted",getPermissionState("notifications")==PermissionState.GRANTED);call.resolve(r);}
 @PluginMethod public void schedule(PluginCall call){
  String id=call.getString("id"),title=call.getString("title");Long when=call.getLong("when");
  if(id==null||title==null||when==null||when<=System.currentTimeMillis()){call.reject("A reminder needs an ID, title, and future time.");return;}
  Context c=getContext();c.getSharedPreferences(ReminderAlarmReceiver.PREFS,Context.MODE_PRIVATE).edit().putString(id,title+"|"+when).apply();
  scheduleAlarm(c,id,title,when);JSObject r=new JSObject();r.put("scheduled",true);call.resolve(r);
 }
 @PluginMethod public void cancel(PluginCall call){
  String id=call.getString("id");if(id==null){call.reject("Reminder ID is required.");return;}
  Context c=getContext();c.getSharedPreferences(ReminderAlarmReceiver.PREFS,Context.MODE_PRIVATE).edit().remove(id).apply();
  Intent i=new Intent(c,ReminderAlarmReceiver.class).putExtra("id",id);
  PendingIntent p=PendingIntent.getBroadcast(c,id.hashCode(),i,PendingIntent.FLAG_UPDATE_CURRENT|PendingIntent.FLAG_IMMUTABLE);
  ((AlarmManager)c.getSystemService(Context.ALARM_SERVICE)).cancel(p);p.cancel();JSObject r=new JSObject();r.put("cancelled",true);call.resolve(r);
 }
 static void scheduleAlarm(Context c,String id,String title,long when){
  Intent i=new Intent(c,ReminderAlarmReceiver.class).putExtra("id",id).putExtra("title",title);
  PendingIntent p=PendingIntent.getBroadcast(c,id.hashCode(),i,PendingIntent.FLAG_UPDATE_CURRENT|PendingIntent.FLAG_IMMUTABLE);
  AlarmManager a=(AlarmManager)c.getSystemService(Context.ALARM_SERVICE);
  if(Build.VERSION.SDK_INT>=31&&a.canScheduleExactAlarms())a.setExactAndAllowWhileIdle(AlarmManager.RTC_WAKEUP,when,p);
  else if(Build.VERSION.SDK_INT>=23)a.setAndAllowWhileIdle(AlarmManager.RTC_WAKEUP,when,p);
  else a.set(AlarmManager.RTC_WAKEUP,when,p);
 }
}
