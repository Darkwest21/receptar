package cz.darkwest.receptar;

import android.os.Bundle;
import com.getcapacitor.BridgeActivity;

public class MainActivity extends BridgeActivity {
    @Override
    public void onCreate(Bundle savedInstanceState) {
        registerPlugin(TimerNotifPlugin.class);
        registerPlugin(LocalAIPlugin.class);
        registerPlugin(UpdaterPlugin.class);
        registerPlugin(AlarmSoundPlugin.class);
        super.onCreate(savedInstanceState);
    }
}
