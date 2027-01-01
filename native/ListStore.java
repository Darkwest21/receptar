package cz.darkwest.receptar;

import android.content.Context;
import android.content.SharedPreferences;
import org.json.JSONArray;
import org.json.JSONException;
import org.json.JSONObject;

// Data pro widget se seznamem. Odškrtnutí z plochy čekají ve frontě, dokud si je appka nepřevezme.
final class ListStore {
    static SharedPreferences p(Context c) { return c.getSharedPreferences("listwidget", Context.MODE_PRIVATE); }

    static synchronized JSONObject data(Context c) {
        try { return new JSONObject(p(c).getString("data", "{}")); } catch (JSONException e) { return new JSONObject(); }
    }

    private static JSONArray pending(Context c) {
        try { return new JSONArray(p(c).getString("pending", "[]")); } catch (JSONException e) { return new JSONArray(); }
    }

    // appka poslala nový stav; co ještě nepřevzala, platí víc
    static synchronized void set(Context c, String json) throws JSONException {
        JSONObject d = new JSONObject(json);
        JSONArray q = pending(c);
        for (int i = 0; i < q.length(); i++) apply(d, q.getJSONObject(i));
        p(c).edit().putString("data", d.toString()).commit();
    }

    private static void apply(JSONObject d, JSONObject t) throws JSONException {
        JSONArray a = d.optJSONArray("items");
        if (a == null || !d.optString("id").equals(t.optString("l"))) return;
        for (int i = 0; i < a.length(); i++) {
            JSONObject x = a.getJSONObject(i);
            if (x.optString("n").equals(t.optString("n"))) x.put("d", t.optInt("d"));
        }
    }

    static synchronized void toggle(Context c, String list, String name) {
        try {
            JSONObject d = data(c);
            JSONArray a = d.optJSONArray("items");
            if (a == null || !d.optString("id").equals(list)) return;
            for (int i = 0; i < a.length(); i++) {
                JSONObject x = a.getJSONObject(i);
                if (!x.optString("n").equals(name)) continue;
                JSONObject t = new JSONObject().put("l", list).put("n", name).put("d", x.optInt("d") == 0 ? 1 : 0);
                apply(d, t);
                p(c).edit().putString("data", d.toString()).putString("pending", pending(c).put(t).toString()).commit();
                return;
            }
        } catch (JSONException e) { }
    }

    static synchronized String take(Context c) {
        String q = p(c).getString("pending", "[]");
        p(c).edit().remove("pending").commit();
        return q;
    }
}
