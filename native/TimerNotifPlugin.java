package cz.darkwest.receptar;

import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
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
    static final String CH = "timer_live";

    @Override
    public void load() { inst = this; }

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
