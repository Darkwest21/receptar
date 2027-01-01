package cz.darkwest.receptar;

import android.appwidget.AppWidgetManager;
import android.content.ComponentName;
import android.content.Context;
import android.content.Intent;
import android.os.Build;
import android.util.Base64;
import com.getcapacitor.JSObject;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;
import java.io.File;
import java.io.FileOutputStream;

@CapacitorPlugin(name = "CartWidget")
public class CartWidgetPlugin extends Plugin {
    static CartWidgetPlugin inst;
    static boolean open;

    @Override
    public void load() { inst = this; }

    static void take(Intent i) {
        if (i == null || !CartWidgetProvider.OPEN.equals(i.getAction())) return;
        // otevření z posledních aplikací není nové ťuknutí na widget
        boolean history = (i.getFlags() & Intent.FLAG_ACTIVITY_LAUNCHED_FROM_HISTORY) != 0;
        i.setAction(Intent.ACTION_MAIN);
        if (history) return;
        open = true;
        if (inst != null) inst.notifyListeners("open", new JSObject(), true);
    }

    @PluginMethod
    public void set(PluginCall call) {
        try {
            String png = call.getString("png", "");
            Context c = getContext();
            File tmp = new File(c.getFilesDir(), "widget.tmp");
            try (FileOutputStream o = new FileOutputStream(tmp)) {
                o.write(Base64.decode(png.substring(png.indexOf(',') + 1), Base64.DEFAULT));
            }
            if (!tmp.renameTo(new File(c.getFilesDir(), "widget.png"))) throw new Exception("rename");
            c.getSharedPreferences("widget", Context.MODE_PRIVATE).edit().putString("label", call.getString("label", "Košík")).apply();
            int[] ids = CartWidgetProvider.ids(c);
            if (ids.length > 0) CartWidgetProvider.draw(c, AppWidgetManager.getInstance(c), ids);
            call.resolve();
        } catch (Exception e) { call.reject(String.valueOf(e.getMessage())); }
    }

    static void ticked() { if (inst != null) inst.notifyListeners("tick", new JSObject()); }

    @PluginMethod
    public void setList(PluginCall call) {
        try {
            ListStore.set(getContext(), call.getString("json", "{}"));
            ListWidgetProvider.refresh(getContext());
            call.resolve();
        } catch (Exception e) { call.reject(String.valueOf(e.getMessage())); }
    }

    @PluginMethod
    public void ticks(PluginCall call) {
        JSObject o = new JSObject();
        o.put("json", ListStore.take(getContext()));
        call.resolve(o);
    }

    @PluginMethod
    public void info(PluginCall call) {
        JSObject o = new JSObject();
        o.put("count", CartWidgetProvider.ids(getContext()).length);
        o.put("lists", ListWidgetProvider.ids(getContext()).length);
        call.resolve(o);
    }

    @PluginMethod
    public void get(PluginCall call) {
        JSObject o = new JSObject();
        o.put("open", open);
        open = false;
        call.resolve(o);
    }

    // nabídne přidání widgetu na plochu (používá automatický test)
    @PluginMethod
    public void pin(PluginCall call) {
        JSObject o = new JSObject();
        boolean ok = false;
        if (Build.VERSION.SDK_INT >= 26) {
            AppWidgetManager m = AppWidgetManager.getInstance(getContext());
            if (m.isRequestPinAppWidgetSupported()) ok = m.requestPinAppWidget(new ComponentName(getContext(), call.getBoolean("list", false) ? ListWidgetProvider.class : CartWidgetProvider.class), null, null);
        }
        o.put("ok", ok);
        call.resolve(o);
    }
}
