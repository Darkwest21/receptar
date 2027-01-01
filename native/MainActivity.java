package cz.darkwest.receptar;

import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.content.Intent;
import android.os.Build;
import android.os.Bundle;
import com.getcapacitor.BridgeActivity;

public class MainActivity extends BridgeActivity {
    @Override
    public void onCreate(Bundle savedInstanceState) {
        registerPlugin(TimerNotifPlugin.class);
        registerPlugin(LocalAIPlugin.class);
        registerPlugin(UpdaterPlugin.class);
        registerPlugin(AlarmSoundPlugin.class);
        registerPlugin(ShareInPlugin.class);
        registerPlugin(CartWidgetPlugin.class);
        super.onCreate(savedInstanceState);
        ShareInPlugin.take(getIntent());
        CartWidgetPlugin.take(getIntent());
        noBadges();
    }

    // Na ikoně appky nikdy nesvítí červené číslo ani tečka.
    private void noBadges() {
        try {
            NotificationManager nm = (NotificationManager) getSystemService(NOTIFICATION_SERVICE);
            nm.cancel(7707); // hláška "aktualizováno" po otevření appky zmizí
            if (Build.VERSION.SDK_INT < 26) return;
            NotificationChannel ch = new NotificationChannel("info", "Upozornění", NotificationManager.IMPORTANCE_DEFAULT);
            ch.setShowBadge(false);
            nm.createNotificationChannel(ch);
            for (String old : new String[]{"upd", "timer_ring2", "timer_live", "work_bg"}) {
                try { nm.deleteNotificationChannel(old); } catch (Exception e) { }
            }
        } catch (Exception e) { }
    }

    @Override
    protected void onNewIntent(Intent intent) {
        super.onNewIntent(intent);
        ShareInPlugin.take(intent);
        CartWidgetPlugin.take(intent);
    }
}
