package cz.darkwest.receptar;

import android.content.Context;
import android.content.Intent;
import android.net.Uri;
import android.os.Build;
import android.util.Base64;
import android.util.Log;
import com.getcapacitor.JSArray;
import com.getcapacitor.JSObject;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;
import java.io.ByteArrayOutputStream;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;

@CapacitorPlugin(name = "ShareIn")
public class ShareInPlugin extends Plugin {
    static ShareInPlugin inst;
    static String pending;
    static ArrayList<Uri> pendingImgs;
    static Uri pendingFile;

    @Override
    public void load() { inst = this; }

    @SuppressWarnings("deprecation")
    static void take(Intent i) {
        try {
            if (i == null) return;
            String a = i.getAction();
            if (!Intent.ACTION_SEND.equals(a) && !Intent.ACTION_SEND_MULTIPLE.equals(a)) return;
            String type = i.getType() == null ? "" : i.getType();
            if (type.startsWith("image/")) {
                ArrayList<Uri> L = new ArrayList<>();
                if (Intent.ACTION_SEND_MULTIPLE.equals(a)) {
                    ArrayList<Uri> x = Build.VERSION.SDK_INT >= 33 ? i.getParcelableArrayListExtra(Intent.EXTRA_STREAM, Uri.class) : i.getParcelableArrayListExtra(Intent.EXTRA_STREAM);
                    if (x != null) L.addAll(x);
                } else {
                    Uri u = Build.VERSION.SDK_INT >= 33 ? i.getParcelableExtra(Intent.EXTRA_STREAM, Uri.class) : i.getParcelableExtra(Intent.EXTRA_STREAM);
                    if (u != null) L.add(u);
                }
                if (L.isEmpty()) return;
                pendingImgs = L;
            } else {
                String t = i.getStringExtra(Intent.EXTRA_TEXT);
                String s = i.getStringExtra(Intent.EXTRA_SUBJECT);
                if (t == null) {
                    // sdílený soubor (recept nebo záloha Receptáře)
                    Uri u = Build.VERSION.SDK_INT >= 33 ? i.getParcelableExtra(Intent.EXTRA_STREAM, Uri.class) : i.getParcelableExtra(Intent.EXTRA_STREAM);
                    if (u == null) return;
                    pendingFile = u;
                } else {
                    if (s != null && !t.contains(s)) t = s + "\n" + t;
                    pending = t;
                }
            }
            Log.d("ShareIn", "take " + type + " inst=" + (inst != null));
            i.setAction(Intent.ACTION_MAIN);
            if (inst != null) inst.notifyListeners("shared", new JSObject(), true);
        } catch (Exception e) { Log.e("ShareIn", "take", e); }
    }

    @PluginMethod
    public void get(PluginCall call) {
        JSObject o = new JSObject();
        if (pending != null) { o.put("text", pending); pending = null; }
        if (pendingImgs != null) {
            ArrayList<Uri> L = pendingImgs; pendingImgs = null;
            JSArray arr = new JSArray();
            Context c = getContext();
            for (Uri u : L) {
                try (InputStream in = c.getContentResolver().openInputStream(u)) {
                    if (in == null) continue;
                    ByteArrayOutputStream bo = new ByteArrayOutputStream();
                    byte[] b = new byte[65536]; int n;
                    while ((n = in.read(b)) > 0) { bo.write(b, 0, n); if (bo.size() > 25_000_000) break; }
                    String mt = c.getContentResolver().getType(u);
                    arr.put("data:" + (mt == null ? "image/jpeg" : mt) + ";base64," + Base64.encodeToString(bo.toByteArray(), Base64.NO_WRAP));
                } catch (Exception e) { Log.e("ShareIn", "img", e); }
            }
            o.put("imgs", arr);
        }
        if (pendingFile != null) {
            Uri u = pendingFile; pendingFile = null;
            try (InputStream in = getContext().getContentResolver().openInputStream(u)) {
                ByteArrayOutputStream bo = new ByteArrayOutputStream();
                byte[] b = new byte[65536]; int n;
                while (in != null && (n = in.read(b)) > 0) { bo.write(b, 0, n); if (bo.size() > 40_000_000) break; }
                o.put("file", new String(bo.toByteArray(), StandardCharsets.UTF_8));
            } catch (Exception e) { Log.e("ShareIn", "file", e); }
        }
        call.resolve(o);
    }
}
