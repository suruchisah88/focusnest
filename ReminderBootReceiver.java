package com.suru.dayplanner;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import java.util.Map;
public class ReminderBootReceiver extends BroadcastReceiver {
 @Override public void onReceive(Context c,Intent i){
  if(!Intent.ACTION_BOOT_COMPLETED.equals(i.getAction())&&!Intent.ACTION_MY_PACKAGE_REPLACED.equals(i.getAction()))return;
  Map<String,?> saved=c.getSharedPreferences(ReminderAlarmReceiver.PREFS,Context.MODE_PRIVATE).getAll();long now=System.currentTimeMillis();
  for(Map.Entry<String,?> e:saved.entrySet()){
   if(!(e.getValue() instanceof String))continue;String v=(String)e.getValue();int split=v.lastIndexOf('|');if(split<0)continue;
   String title=v.substring(0,split);long when;try{when=Long.parseLong(v.substring(split+1));}catch(NumberFormatException ex){continue;}
   if(when>now)ReminderSchedulerPlugin.scheduleAlarm(c,e.getKey(),title,when);
  }
 }
}
