package org.fazad.rappels;

import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.content.Context;
import android.content.Intent;
import android.os.Build;

import androidx.core.app.NotificationCompat;
import androidx.core.app.NotificationManagerCompat;

/** Affiche une notification (canal « Rappels · L'Arène des Maths »). Ne plante jamais : en cas de souci, elle se tait. */
final class Notifier {
    static final String CANAL = "mq_rappels";

    private Notifier() {}

    static void poster(Context ctx, int id, String titre, String texte) {
        try {
            if (Build.VERSION.SDK_INT >= 26) {
                NotificationChannel canal = new NotificationChannel(CANAL, "Rappels · L'Arène des Maths", NotificationManager.IMPORTANCE_DEFAULT);
                canal.setDescription("Rappel du soir et nouvelles de tes solutions");
                NotificationManager nm = (NotificationManager) ctx.getSystemService(Context.NOTIFICATION_SERVICE);
                if (nm != null) nm.createNotificationChannel(canal);
            }
            PendingIntent ouvrir = null;
            Intent lancement = ctx.getPackageManager().getLaunchIntentForPackage(ctx.getPackageName());
            if (lancement != null) {
                lancement.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_CLEAR_TOP);
                int drapeaux = PendingIntent.FLAG_UPDATE_CURRENT | (Build.VERSION.SDK_INT >= 23 ? PendingIntent.FLAG_IMMUTABLE : 0);
                ouvrir = PendingIntent.getActivity(ctx, 0, lancement, drapeaux);
            }
            NotificationCompat.Builder b = new NotificationCompat.Builder(ctx, CANAL)
                    .setSmallIcon(ctx.getApplicationInfo().icon)
                    .setContentTitle(titre)
                    .setContentText(texte)
                    .setStyle(new NotificationCompat.BigTextStyle().bigText(texte))
                    .setPriority(NotificationCompat.PRIORITY_DEFAULT)
                    .setAutoCancel(true);
            if (ouvrir != null) b.setContentIntent(ouvrir);
            NotificationManagerCompat.from(ctx).notify(id, b.build());
        } catch (Throwable t) {
            // pas de permission, pas d'icône… : on n'insiste pas
        }
    }
}
