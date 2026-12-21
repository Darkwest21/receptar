package cz.darkwest.receptar;

import android.content.Intent;
import com.getcapacitor.JSObject;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;

@CapacitorPlugin(name = "ShareIn")
public class ShareInPlugin extends Plugin {
    static ShareInPlugin inst;
    static String pending;

    @Override
    public void load() { inst = this; }

    static void take(Intent i) {
        try {
            if (i == null || !Intent.ACTION_SEND.equals(i.getAction())) return;
            String t = i.getStringExtra(Intent.EXTRA_TEXT);
            String s = i.getStringExtra(Intent.EXTRA_SUBJECT);
            if (t == null) return;
            if (s != null && !t.contains(s)) t = s + "\n" + t;
            pending = t;
            i.setAction(Intent.ACTION_MAIN);
            if (inst != null) {
                JSObject o = new JSObject();
                o.put("text", t);
                inst.notifyListeners("shared", o, true);
            }
        } catch (Exception e) { }
    }

    @PluginMethod
    public void get(PluginCall call) {
        JSObject o = new JSObject();
        if (pending != null) { o.put("text", pending); pending = null; }
        call.resolve(o);
    }
}
