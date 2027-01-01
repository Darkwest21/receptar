package cz.darkwest.receptar;

import android.content.Context;
import android.content.Intent;
import android.graphics.Paint;
import android.widget.RemoteViews;
import android.widget.RemoteViewsService;
import org.json.JSONArray;
import org.json.JSONObject;

public class ListWidgetService extends RemoteViewsService {
    @Override
    public RemoteViewsFactory onGetViewFactory(Intent intent) {
        final Context c = getApplicationContext();
        return new RemoteViewsFactory() {
            private JSONArray items = new JSONArray();
            private String list = "";
            private void load() {
                JSONObject d = ListStore.data(c);
                JSONArray a = d.optJSONArray("items");
                items = a != null ? a : new JSONArray();
                list = d.optString("id");
            }
            @Override public void onCreate() { load(); }
            @Override public void onDataSetChanged() { load(); }
            @Override public void onDestroy() { }
            @Override public int getCount() { return items.length(); }
            @Override public RemoteViews getViewAt(int i) {
                JSONObject x = items.optJSONObject(i);
                if (x == null) return null;
                boolean done = x.optInt("d") != 0;
                RemoteViews v = new RemoteViews(c.getPackageName(), R.layout.list_widget_row);
                v.setTextViewText(R.id.lw_text, x.optString("t"));
                v.setTextColor(R.id.lw_text, done ? 0xFF8A8579 : 0xFFE9E4DA);
                v.setInt(R.id.lw_text, "setPaintFlags", Paint.ANTI_ALIAS_FLAG | (done ? Paint.STRIKE_THRU_TEXT_FLAG : 0));
                v.setImageViewResource(R.id.lw_box, done ? R.drawable.lw_box_on : R.drawable.lw_box);
                v.setOnClickFillInIntent(R.id.lw_row, new Intent().putExtra("l", list).putExtra("n", x.optString("n")));
                return v;
            }
            @Override public RemoteViews getLoadingView() { return null; }
            @Override public int getViewTypeCount() { return 1; }
            @Override public long getItemId(int i) { return i; }
            @Override public boolean hasStableIds() { return false; }
        };
    }
}
