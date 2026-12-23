package cz.darkwest.receptar;

import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.os.Build;
import androidx.core.app.NotificationCompat;

public class UpdatedReceiver extends BroadcastReceiver {
    @Override
    public void onReceive(Context c, Intent i) {
        if (i == null || !Intent.ACTION_MY_PACKAGE_REPLACED.equals(i.getAction())) return;
        try {
            NotificationManager nm = (NotificationManager) c.getSystemService(Context.NOTIFICATION_SERVICE);
            if (Build.VERSION.SDK_INT >= 26) {
                NotificationChannel ch = new NotificationChannel("upd2", "Aktualizace", NotificationManager.IMPORTANCE_HIGH);
                ch.setShowBadge(false);
                nm.createNotificationChannel(ch);
            }
            Intent open = c.getPackageManager().getLaunchIntentForPackage(c.getPackageName());
            if (open == null) return;
            open.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_CLEAR_TOP);
            PendingIntent pi = PendingIntent.getActivity(c, 7, open, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);
            String lang = java.util.Locale.getDefault().getLanguage();
            String t = "ru".equals(lang) || "uk".equals(lang) ? "Рецептарь обновлён" : "cs".equals(lang) ? "Receptář je aktualizovaný" : "Receptář updated";
            String b = "ru".equals(lang) || "uk".equals(lang) ? "Нажмите, чтобы открыть" : "cs".equals(lang) ? "Klepni a otevři novou verzi" : "Tap to open the new version";
            NotificationCompat.Builder nb = new NotificationCompat.Builder(c, "upd2")
                .setSmallIcon(c.getApplicationInfo().icon)
                .setContentTitle(t).setContentText(b)
                .setContentIntent(pi).setAutoCancel(true)
                .setPriority(NotificationCompat.PRIORITY_HIGH);
            nm.notify(7707, nb.build());
        } catch (Exception e) { }
    }
}
