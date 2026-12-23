package cz.darkwest.receptar;

import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.AlarmManager;
import android.app.PendingIntent;
import android.content.Context;
import android.content.Intent;
import android.os.Build;
import android.os.SystemClock;
import android.view.View;
import android.widget.RemoteViews;
import com.getcapacitor.JSObject;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;

// Živé odpočítávání časovače v notifikaci (systém ho počítá sám, i když appka spí)
@CapacitorPlugin(name = "TimerNotif")
public class TimerNotifPlugin extends Plugin {
    static TimerNotifPlugin inst;
    static final String CH = "timer_live2";

    static volatile boolean fg = true;

    @Override
    public void load() { inst = this; fg = true; }

    @Override
    protected void handleOnResume() { fg = true; }

    @Override
    protected void handleOnPause() { fg = false; }

    private PendingIntent ringPi(Context c, int id, String title, String body, String chname, int flag) {
        Intent i = new Intent(c, TimerRingReceiver.class);
        i.setAction("cz.darkwest.receptar.RING_" + id);
        i.putExtra("id", id);
        if (title != null) i.putExtra("title", title);
        if (body != null) i.putExtra("body", body);
        if (chname != null) i.putExtra("chname", chname);
        return PendingIntent.getBroadcast(c, id, i, flag | PendingIntent.FLAG_IMMUTABLE);
    }

    @PluginMethod
    public void ring(PluginCall call) {
        JSObject r = new JSObject();
        try {
            Context c = getContext();
            int id = call.getInt("id", 1);
            long at = call.getLong("at", 0L);
            AlarmManager amg = (AlarmManager) c.getSystemService(Context.ALARM_SERVICE);
            PendingIntent pi = ringPi(c, id, call.getString("title", ""), call.getString("body", ""), call.getString("chname", null), PendingIntent.FLAG_UPDATE_CURRENT);
            boolean exact = Build.VERSION.SDK_INT < 31 || amg.canScheduleExactAlarms();
            if (exact) {
                Intent li = c.getPackageManager().getLaunchIntentForPackage(c.getPackageName());
                PendingIntent show = li == null ? null : PendingIntent.getActivity(c, id + 7, li, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);
                amg.setAlarmClock(new AlarmManager.AlarmClockInfo(at, show), pi);
            } else if (Build.VERSION.SDK_INT >= 23) {
                amg.setAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, at, pi);
            } else {
                amg.set(AlarmManager.RTC_WAKEUP, at, pi);
            }
            r.put("exact", exact);
            call.resolve(r);
        } catch (Exception e) { call.reject(String.valueOf(e)); }
    }

    @PluginMethod
    public void cancelRing(PluginCall call) {
        try {
            Context c = getContext();
            int id = call.getInt("id", 1);
            PendingIntent pi = ringPi(c, id, null, null, null, PendingIntent.FLAG_NO_CREATE);
            if (pi != null) { ((AlarmManager) c.getSystemService(Context.ALARM_SERVICE)).cancel(pi); pi.cancel(); }
            ((NotificationManager) c.getSystemService(Context.NOTIFICATION_SERVICE)).cancel(id);
        } catch (Exception e) { }
        call.resolve();
    }

    @PluginMethod
    public void exactOk(PluginCall call) {
        JSObject r = new JSObject();
        try { r.put("ok", Build.VERSION.SDK_INT < 31 || ((AlarmManager) getContext().getSystemService(Context.ALARM_SERVICE)).canScheduleExactAlarms()); } catch (Exception e) { r.put("ok", false); }
        call.resolve(r);
    }

    @PluginMethod
    public void exactSettings(PluginCall call) {
        try {
            Intent i = new Intent(android.provider.Settings.ACTION_REQUEST_SCHEDULE_EXACT_ALARM, android.net.Uri.parse("package:" + getContext().getPackageName()));
            i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
            getContext().startActivity(i);
        } catch (Exception e) { }
        call.resolve();
    }

    static void emit(int id, String act) {
        if (inst == null) return;
        JSObject o = new JSObject();
        o.put("id", id);
        o.put("act", act);
        inst.notifyListeners("action", o, true);
    }

    private PendingIntent act(Context c, int id, String a, int rq) {
        Intent i = new Intent(c, TimerActionReceiver.class);
        i.setAction("cz.darkwest.receptar.TIMER_" + a + "_" + id);
        i.putExtra("id", id);
        i.putExtra("act", a);
        return PendingIntent.getBroadcast(c, rq, i, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);
    }

    @SuppressWarnings("deprecation")
    @PluginMethod
    public void show(PluginCall call) {
        try {
            Context c = getContext();
            NotificationManager nm = (NotificationManager) c.getSystemService(Context.NOTIFICATION_SERVICE);
            if (Build.VERSION.SDK_INT >= 26 && nm.getNotificationChannel(CH) == null) {
                NotificationChannel ch = new NotificationChannel(CH, call.getString("channel", "Časovač"), NotificationManager.IMPORTANCE_LOW);
                ch.setSound(null, null);
                ch.enableVibration(false);
                ch.setShowBadge(false);
                nm.createNotificationChannel(ch);
            }
            int id = call.getInt("id", 1);
            long end = call.getLong("end", 0L);
            boolean paused = call.getBoolean("paused", false);
            String title = call.getString("title", "");
            String body = call.getString("body", "");
            long leftMs = call.getLong("left", 0L);
            String sub = call.getString("sub", "");
            Notification.Builder b = Build.VERSION.SDK_INT >= 26 ? new Notification.Builder(c, CH) : new Notification.Builder(c);
            b.setSmallIcon(android.R.drawable.ic_lock_idle_alarm)
                .setContentTitle(sub.length() > 0 ? sub : title)
                .setOngoing(true)
                .setOnlyAlertOnce(true)
                .setAutoCancel(false);
            if (Build.VERSION.SDK_INT >= 24) {
                // velké odpočítávání místo názvu, v hlavičce jen "Receptář · Časovač"
                RemoteViews rv = new RemoteViews(c.getPackageName(), R.layout.timer_notif);
                long left = paused ? leftMs : end - System.currentTimeMillis();
                if (left < 0) left = 0;
                rv.setChronometer(R.id.tn_chrono, SystemClock.elapsedRealtime() + left, null, !paused);
                rv.setChronometerCountDown(R.id.tn_chrono, true);
                if (body != null && body.length() > 0) {
                    rv.setTextViewText(R.id.tn_text, body);
                    rv.setViewVisibility(R.id.tn_text, View.VISIBLE);
                } else {
                    rv.setViewVisibility(R.id.tn_text, View.GONE);
                }
                b.setStyle(new Notification.DecoratedCustomViewStyle())
                    .setCustomContentView(rv)
                    .setCustomBigContentView(rv)
                    .setShowWhen(false);
                if (sub.length() > 0) b.setSubText(sub);
                if (!paused && Build.VERSION.SDK_INT >= 26 && left > 0) b.setTimeoutAfter(left + 1500);
            } else if (!paused && end > 0) {
                b.setContentTitle(title).setWhen(end).setShowWhen(true).setUsesChronometer(true);
                if (body != null && body.length() > 0) b.setContentText(body);
            } else {
                b.setContentTitle(title).setShowWhen(false).setContentText(body);
            }
            Intent li = c.getPackageManager().getLaunchIntentForPackage(c.getPackageName());
            if (li != null) {
                li.setFlags(Intent.FLAG_ACTIVITY_SINGLE_TOP | Intent.FLAG_ACTIVITY_NEW_TASK);
                b.setContentIntent(PendingIntent.getActivity(c, id, li, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE));
            }
            b.addAction(0, "−1 min", act(c, id, "minus", id + 11));
            b.addAction(0, "+1 min", act(c, id, "plus", id + 12));
            b.addAction(0, paused ? "▶" : "⏸", act(c, id, "pause", id + 13));
            nm.notify(id, b.build());
            call.resolve();
        } catch (Exception e) {
            call.reject(String.valueOf(e.getMessage()));
        }
    }

    // kolik bajtů appka opravdu stáhla (po zabalení), měří systém
    @PluginMethod
    public void rx(PluginCall call) {
        JSObject r = new JSObject();
        r.put("rx", android.net.TrafficStats.getUidRxBytes(android.os.Process.myUid()));
        call.resolve(r);
    }

    @PluginMethod
    public void keepAlive(PluginCall call) {
        try {
            Context c = getContext();
            Intent i = new Intent(c, KeepAliveService.class);
            if (call.getBoolean("on", false)) {
                i.putExtra("text", call.getString("text", "Receptář"));
                if (Build.VERSION.SDK_INT >= 26) c.startForegroundService(i); else c.startService(i);
            } else {
                c.stopService(i);
            }
        } catch (Exception e) { }
        call.resolve();
    }

    @PluginMethod
    public void cancel(PluginCall call) {
        try {
            NotificationManager nm = (NotificationManager) getContext().getSystemService(Context.NOTIFICATION_SERVICE);
            nm.cancel(call.getInt("id", 1));
        } catch (Exception e) { }
        call.resolve();
    }
}
