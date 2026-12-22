package cz.darkwest.receptar;

import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.graphics.Rect;
import android.util.Base64;
import com.getcapacitor.JSArray;
import com.getcapacitor.JSObject;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;
import com.google.mlkit.common.model.DownloadConditions;
import com.google.mlkit.common.model.RemoteModelManager;
import com.google.mlkit.nl.translate.TranslateLanguage;
import com.google.mlkit.nl.translate.TranslateRemoteModel;
import com.google.mlkit.nl.translate.Translation;
import com.google.mlkit.nl.translate.Translator;
import com.google.mlkit.nl.translate.TranslatorOptions;
import com.google.mlkit.vision.common.InputImage;
import com.google.mlkit.vision.text.Text;
import com.google.mlkit.vision.text.TextRecognition;
import com.google.mlkit.vision.text.TextRecognizer;
import com.google.mlkit.vision.text.latin.TextRecognizerOptions;
import java.util.HashMap;
import java.util.Map;

// Překlad a čtení textu z fotky přímo v telefonu (Google ML Kit, zdarma, offline)
@CapacitorPlugin(name = "LocalAI")
public class LocalAIPlugin extends Plugin {
    private final Map<String, Translator> tr = new HashMap<>();
    private TextRecognizer rec;

    @PluginMethod
    public void translate(PluginCall call) {
        String from = TranslateLanguage.fromLanguageTag(call.getString("from", "cs"));
        String to = TranslateLanguage.fromLanguageTag(call.getString("to", "en"));
        String text = call.getString("text", "");
        if (from == null || to == null) { call.reject("unsupported"); return; }
        if (from.equals(to) || text.trim().isEmpty()) { JSObject o = new JSObject(); o.put("text", text); call.resolve(o); return; }
        String key = from + ">" + to;
        Translator t = tr.get(key);
        if (t == null) {
            t = Translation.getClient(new TranslatorOptions.Builder().setSourceLanguage(from).setTargetLanguage(to).build());
            tr.put(key, t);
        }
        final Translator tt = t;
        tt.downloadModelIfNeeded(new DownloadConditions.Builder().build())
            .addOnSuccessListener(v -> tt.translate(text)
                .addOnSuccessListener(r -> { JSObject o = new JSObject(); o.put("text", r); call.resolve(o); })
                .addOnFailureListener(e -> call.reject("translate: " + e.getMessage())))
            .addOnFailureListener(e -> call.reject("download: " + e.getMessage()));
    }

    @PluginMethod
    public void models(PluginCall call) {
        RemoteModelManager.getInstance().getDownloadedModels(TranslateRemoteModel.class)
            .addOnSuccessListener(set -> {
                JSArray a = new JSArray();
                for (TranslateRemoteModel m : set) a.put(m.getLanguage());
                JSObject o = new JSObject();
                o.put("langs", a);
                call.resolve(o);
            })
            .addOnFailureListener(e -> call.reject(String.valueOf(e.getMessage())));
    }

    // řádek s polohou: t text, x y w h rámeček, a sklon, e slova [text, x0, x1, jistota, y0, y1] – podle toho detektor pozná sloupce a tabulky
    private static JSObject line(Text.Line l) {
        Rect r = l.getBoundingBox();
        if (r == null) return null;
        JSObject j = new JSObject();
        j.put("t", l.getText());
        j.put("x", r.left);
        j.put("y", r.top);
        j.put("w", r.width());
        j.put("h", r.height());
        j.put("a", Math.round(l.getAngle()));
        JSArray e = new JSArray();
        for (Text.Element w : l.getElements()) {
            Rect q = w.getBoundingBox();
            if (q == null) continue;
            JSArray k = new JSArray();
            k.put(w.getText());
            k.put(q.left);
            k.put(q.right);
            k.put(Math.round(w.getConfidence() * 100));
            k.put(q.top);
            k.put(q.bottom);
            e.put(k);
        }
        j.put("e", e);
        return j;
    }

    @PluginMethod
    public void ocr(PluginCall call) {
        try {
            String b64 = call.getString("image", "");
            int i = b64.indexOf(",");
            if (i >= 0) b64 = b64.substring(i + 1);
            byte[] bytes = Base64.decode(b64, Base64.DEFAULT);
            Bitmap bm = BitmapFactory.decodeByteArray(bytes, 0, bytes.length);
            if (bm == null) { call.reject("image"); return; }
            if (rec == null) rec = TextRecognition.getClient(TextRecognizerOptions.DEFAULT_OPTIONS);
            rec.process(InputImage.fromBitmap(bm, 0))
                .addOnSuccessListener(res -> {
                    StringBuilder sb = new StringBuilder();
                    JSArray lines = new JSArray();
                    for (Text.TextBlock b : res.getTextBlocks()) {
                        for (Text.Line l : b.getLines()) {
                            sb.append(l.getText()).append('\n');
                            JSObject j = line(l);
                            if (j != null) lines.put(j);
                        }
                        sb.append('\n');
                    }
                    JSObject o = new JSObject();
                    o.put("text", sb.toString());
                    o.put("lines", lines);
                    o.put("w", bm.getWidth());
                    o.put("h", bm.getHeight());
                    call.resolve(o);
                })
                .addOnFailureListener(e -> call.reject("ocr: " + e.getMessage()));
        } catch (Exception e) {
            call.reject(String.valueOf(e.getMessage()));
        }
    }
}
