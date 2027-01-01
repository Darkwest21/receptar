package cz.darkwest.receptar;

import android.app.PendingIntent;
import android.appwidget.AppWidgetManager;
import android.appwidget.AppWidgetProvider;
import android.content.ComponentName;
import android.content.Context;
import android.content.Intent;
import android.net.Uri;
import android.os.Build;
import android.widget.RemoteViews;
import org.json.JSONArray;
import org.json.JSONObject;

// Widget se seznamem: ťuknutí na řádek odškrtne, ťuknutí na nadpis nebo + otevře Košík.
public class ListWidgetProvider extends AppWidgetProvider {
    static final String TICK = "cz.darkwest.receptar.TICK";

    static int[] ids(Context c) {
        return AppWidgetManager.getInstance(c).getAppWidgetIds(new ComponentName(c, ListWidgetProvider.class));
    }

    @Override
    public void onUpdate(Context c, AppWidgetManager m, int[] ids) { draw(c, m, ids); }

    @Override
    public void onReceive(Context c, Intent i) {
        if (!TICK.equals(i.getAction())) { super.onReceive(c, i); return; }
        ListStore.toggle(c, i.getStringExtra("l"), i.getStringExtra("n"));
        refresh(c);
        CartWidgetPlugin.ticked();
    }

    static void refresh(Context c) {
        int[] ids = ids(c);
        if (ids.length == 0) return;
        AppWidgetManager m = AppWidgetManager.getInstance(c);
        draw(c, m, ids);
        m.notifyAppWidgetViewDataChanged(ids, R.id.lw_list);
    }

    static void draw(Context c, AppWidgetManager m, int[] ids) {
        JSONObject d = ListStore.data(c);
        JSONArray a = d.optJSONArray("items");
        int left = 0;
        for (int i = 0; a != null && i < a.length(); i++) if (a.optJSONObject(i).optInt("d") == 0) left++;
        Intent open = new Intent(c, MainActivity.class).setAction(CartWidgetProvider.OPEN).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_SINGLE_TOP);
        PendingIntent po = PendingIntent.getActivity(c, 8, open, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);
        int mutable = Build.VERSION.SDK_INT >= 31 ? PendingIntent.FLAG_MUTABLE : 0;
        PendingIntent tick = PendingIntent.getBroadcast(c, 9, new Intent(c, ListWidgetProvider.class).setAction(TICK), PendingIntent.FLAG_UPDATE_CURRENT | mutable);
        for (int id : ids) {
            RemoteViews v = new RemoteViews(c.getPackageName(), R.layout.list_widget);
            v.setTextViewText(R.id.lw_title, d.optString("title", "Košík"));
            v.setTextViewText(R.id.lw_count, left > 0 ? String.valueOf(left) : "");
            v.setTextViewText(R.id.lw_empty, d.optString("empty", "Košík je prázdný"));
            Intent s = new Intent(c, ListWidgetService.class).putExtra(AppWidgetManager.EXTRA_APPWIDGET_ID, id);
            s.setData(Uri.parse(s.toUri(Intent.URI_INTENT_SCHEME)));
            v.setRemoteAdapter(R.id.lw_list, s);
            v.setEmptyView(R.id.lw_list, R.id.lw_empty);
            v.setPendingIntentTemplate(R.id.lw_list, tick);
            v.setOnClickPendingIntent(R.id.lw_head, po);
            v.setOnClickPendingIntent(R.id.lw_empty, po);
            m.updateAppWidget(id, v);
        }
    }
}
