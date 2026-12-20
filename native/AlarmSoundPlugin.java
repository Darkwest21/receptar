package cz.darkwest.receptar;

import android.content.Context;
import android.media.AudioAttributes;
import android.media.AudioManager;
import android.media.MediaPlayer;
import android.util.Base64;
import com.getcapacitor.JSObject;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;
import java.io.File;
import java.io.FileOutputStream;

@CapacitorPlugin(name = "AlarmSound")
public class AlarmSoundPlugin extends Plugin {
    private MediaPlayer mp;

    private AudioManager am() { return (AudioManager) getContext().getSystemService(Context.AUDIO_SERVICE); }

    @PluginMethod
    public void volumes(PluginCall call) {
        JSObject r = new JSObject();
        try {
            AudioManager a = am();
            r.put("media", a.getStreamVolume(AudioManager.STREAM_MUSIC));
            r.put("mediaMax", a.getStreamMaxVolume(AudioManager.STREAM_MUSIC));
            r.put("alarm", a.getStreamVolume(AudioManager.STREAM_ALARM));
            r.put("alarmMax", a.getStreamMaxVolume(AudioManager.STREAM_ALARM));
        } catch (Exception e) { }
        call.resolve(r);
    }

    @PluginMethod
    public void has(PluginCall call) {
        String key = call.getString("key", "x");
        JSObject r = new JSObject();
        r.put("ok", new File(getContext().getCacheDir(), "alarm-" + key).exists());
        call.resolve(r);
    }

    @PluginMethod
    public void put(PluginCall call) {
        try {
            String key = call.getString("key", "x");
            byte[] b = Base64.decode(call.getString("b64", ""), Base64.DEFAULT);
            File f = new File(getContext().getCacheDir(), "alarm-" + key);
            FileOutputStream o = new FileOutputStream(f);
            o.write(b);
            o.close();
            call.resolve();
        } catch (Exception e) { call.reject(String.valueOf(e)); }
    }

    @PluginMethod
    public void play(PluginCall call) {
        String key = call.getString("key", "x");
        double vol = call.getDouble("vol", 1.0);
        File f = new File(getContext().getCacheDir(), "alarm-" + key);
        if (!f.exists()) { call.reject("missing"); return; }
        try {
            stopInt();
            mp = new MediaPlayer();
            mp.setAudioAttributes(new AudioAttributes.Builder()
                .setUsage(AudioAttributes.USAGE_ALARM)
                .setContentType(AudioAttributes.CONTENT_TYPE_SONIFICATION).build());
            mp.setDataSource(f.getAbsolutePath());
            float v = (float) Math.max(0, Math.min(1, vol));
            mp.setVolume(v, v);
            mp.setOnCompletionListener(p -> { try { p.release(); } catch (Exception e) { } if (mp == p) mp = null; });
            mp.prepare();
            mp.start();
            call.resolve();
        } catch (Exception e) { call.reject(String.valueOf(e)); }
    }

    private void stopInt() {
        try { if (mp != null) { mp.stop(); mp.release(); } } catch (Exception e) { }
        mp = null;
    }

    @PluginMethod
    public void stop(PluginCall call) { stopInt(); call.resolve(); }
}
