package cz.darkwest.receptar;

import android.content.Intent;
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
        super.onCreate(savedInstanceState);
        ShareInPlugin.take(getIntent());
    }

    @Override
    protected void onNewIntent(Intent intent) {
        super.onNewIntent(intent);
        ShareInPlugin.take(intent);
    }
}
