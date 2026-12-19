package org.fazad.rappels;

import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.content.Context;
import android.content.Intent;
import android.os.Build;

import androidx.core.app.NotificationCompat;
import androidx.core.app.NotificationManagerCompat;

/**
 * Affiche une notification dans le canal de son TYPE : l'élève peut ainsi couper un type de notification précis dans les réglages
 * Android (« Défis reçus », « 👍 reçus »…) sans toucher aux autres. Ne plante jamais : en cas de souci, elle se tait.
 */
final class Notifier {
    /** Ancien canal unique : gardé pour les rappels d'échéance déjà planifiés avant la mise à jour. */
    static final String CANAL = "mq_rappels";

    /** type, identifiant du canal, nom affiché, description, importance (2 faible, 3 normale, 4 haute) */
    private static final String[][] CANAUX = {
            {"quotidien", "mq_quotidien", "Défi du jour", "Le rappel du défi quotidien, seulement si ta mission n'est pas faite", "3"},
            {"opp", "mq_trophees", "Trophées et récompenses", "Quand un trophée ou une récompense est à portée de main", "3"},
            {"retour", "mq_retour", "Reconnexion", "Quand tu ne t'es pas connecté depuis un ou plusieurs jours", "2"},
            {"duel", "mq_duels", "Défis reçus", "Quand un joueur te défie en duel", "4"},
            {"message", "mq_messages", "Nouveaux messages", "Quand un nouveau message t'attend dans la boîte", "3"},
            {"vote", "mq_votes", "👍 reçus", "Quand quelqu'un aime une de tes solutions", "3"},
            {"solution", "mq_solutions", "Tes solutions partagées", "Quand une solution est vérifiée, retenue ou refusée", "3"},
            {"echeance", CANAL, "Échéances des défis", "Rappel avant la fin conseillée d'un grand défi", "3"},
    };

    private Notifier() {}

    private static String[] canal(String type) {
        for (String[] c : CANAUX) if (c[0].equals(type)) return c;
        return CANAUX[CANAUX.length - 1];
    }

    static void poster(Context ctx, int id, String titre, String texte) {
        poster(ctx, id, "echeance", titre, texte);
    }

    static void poster(Context ctx, int id, String type, String titre, String texte) {
        try {
            String[] c = canal(type);
            int importance = Integer.parseInt(c[4]);
            if (Build.VERSION.SDK_INT >= 26) {
                NotificationChannel canal = new NotificationChannel(c[1], c[2], importance);
                canal.setDescription(c[3]);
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
            NotificationCompat.Builder b = new NotificationCompat.Builder(ctx, c[1])
                    .setSmallIcon(ctx.getApplicationInfo().icon)
                    .setContentTitle(titre)
                    .setContentText(texte)
                    .setStyle(new NotificationCompat.BigTextStyle().bigText(texte))
                    .setPriority(importance >= 4 ? NotificationCompat.PRIORITY_HIGH : (importance <= 2 ? NotificationCompat.PRIORITY_LOW : NotificationCompat.PRIORITY_DEFAULT))
                    .setAutoCancel(true);
            if (ouvrir != null) b.setContentIntent(ouvrir);
            NotificationManagerCompat.from(ctx).notify(id, b.build());
        } catch (Throwable t) {
            // pas de permission, pas d'icône… : on n'insiste pas
        }
    }
}
