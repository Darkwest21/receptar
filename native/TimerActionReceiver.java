package cz.darkwest.receptar;

import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;

public class TimerActionReceiver extends BroadcastReceiver {
    @Override
    public void onReceive(Context c, Intent i) {
        TimerNotifPlugin.emit(i.getIntExtra("id", 0), i.getStringExtra("act"));
    }
}
