package cz.darkwest.receptar;

import android.app.PendingIntent;
import android.appwidget.AppWidgetManager;
import android.appwidget.AppWidgetProvider;
import android.content.ComponentName;
import android.content.Context;
import android.content.Intent;
import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.widget.RemoteViews;
import java.io.File;

// Widget „Košík“: obrázek košíku kreslí appka, tady se jen ukáže a ťuknutí otevře seznam.
public class CartWidgetProvider extends AppWidgetProvider {
    static final String OPEN = "cz.darkwest.receptar.CART";

    @Override
    public void onUpdate(Context c, AppWidgetManager m, int[] ids) { draw(c, m, ids); }

    static int[] ids(Context c) {
        return AppWidgetManager.getInstance(c).getAppWidgetIds(new ComponentName(c, CartWidgetProvider.class));
    }

    static void draw(Context c, AppWidgetManager m, int[] ids) {
        RemoteViews v = new RemoteViews(c.getPackageName(), R.layout.cart_widget);
        File f = new File(c.getFilesDir(), "widget.png");
        Bitmap b = f.exists() ? BitmapFactory.decodeFile(f.getPath()) : null;
        if (b != null) v.setImageViewBitmap(R.id.cart_img, b);
        v.setTextViewText(R.id.cart_label, c.getSharedPreferences("widget", Context.MODE_PRIVATE).getString("label", "Košík"));
        Intent i = new Intent(c, MainActivity.class).setAction(OPEN).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_SINGLE_TOP);
        v.setOnClickPendingIntent(R.id.cart_root, PendingIntent.getActivity(c, 7, i, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE));
        m.updateAppWidget(ids, v);
    }
}
