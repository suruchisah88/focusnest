package com.suru.dayplanner;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.os.Build;
import androidx.core.app.NotificationCompat;

public class ReminderAlarmReceiver extends BroadcastReceiver {
 static final String PREFS="suru_native_reminders"; private static final String CHANNEL="suru_gentle_reminders";
 @Override public void onReceive(Context c,Intent intent){
  String id=intent.getStringExtra("id"),title=intent.getStringExtra("title");if(id==null)return;
  if(title==null){String saved=c.getSharedPreferences(PREFS,Context.MODE_PRIVATE).getString(id,"");int split=saved.lastIndexOf('|');title=split>=0?saved.substring(0,split):"You have a reminder";}
  createChannel(c);Intent launch=c.getPackageManager().getLaunchIntentForPackage(c.getPackageName());
  PendingIntent content=launch==null?null:PendingIntent.getActivity(c,id.hashCode(),launch,PendingIntent.FLAG_UPDATE_CURRENT|PendingIntent.FLAG_IMMUTABLE);
  NotificationCompat.Builder b=new NotificationCompat.Builder(c,CHANNEL).setSmallIcon(c.getApplicationInfo().icon).setContentTitle("A little reminder").setContentText(title).setPriority(NotificationCompat.PRIORITY_HIGH).setAutoCancel(true).setCategory(NotificationCompat.CATEGORY_REMINDER);
  if(content!=null)b.setContentIntent(content);NotificationManager m=(NotificationManager)c.getSystemService(Context.NOTIFICATION_SERVICE);
  try{m.notify(id.hashCode(),b.build());}catch(SecurityException ignored){}
  c.getSharedPreferences(PREFS,Context.MODE_PRIVATE).edit().remove(id).apply();
 }
 static void createChannel(Context c){if(Build.VERSION.SDK_INT>=26){NotificationManager m=(NotificationManager)c.getSystemService(Context.NOTIFICATION_SERVICE);if(m.getNotificationChannel(CHANNEL)==null){NotificationChannel ch=new NotificationChannel(CHANNEL,"Gentle reminders",NotificationManager.IMPORTANCE_HIGH);ch.setDescription("Task and study reminders from your planner");m.createNotificationChannel(ch);}}}
}
