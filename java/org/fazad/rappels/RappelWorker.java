package org.fazad.rappels;

import android.content.Context;
import android.content.SharedPreferences;

import androidx.annotation.NonNull;
import androidx.work.Data;
import androidx.work.Worker;
import androidx.work.WorkerParameters;

import java.util.Calendar;

/** Exécuté par WorkManager à l'heure prévue, même si l'application est fermée. */
public class RappelWorker extends Worker {

    public RappelWorker(@NonNull Context contexte, @NonNull WorkerParameters parametres) {
        super(contexte, parametres);
    }

    /** Jamais de notification la nuit ni trop tôt : entre 8 h 00 et 21 h 30 seulement. */
    static boolean heureAcceptable(Calendar maintenant) {
        int minutes = maintenant.get(Calendar.HOUR_OF_DAY) * 60 + maintenant.get(Calendar.MINUTE);
        return minutes >= 8 * 60 && minutes <= 21 * 60 + 30;
    }

    @NonNull
    @Override
    public Result doWork() {
        Context c = getApplicationContext();
        try {
            Data entree = getInputData();
            String type = entree.getString("type");
            SharedPreferences p = c.getSharedPreferences(Rappels.PREFS, Context.MODE_PRIVATE);
            boolean ok = heureAcceptable(Calendar.getInstance());
            if ("quotidien".equals(type)) {
                if (p.getBoolean("q_actif", false)) {
                    String auj = Rappels.aujourdhui();
                    boolean fait = auj.equals(p.getString("fait", ""));
                    boolean dejaPrevenu = auj.equals(p.getString("q_derniere", ""));
                    if (ok && !fait && !dejaPrevenu) {
                        int serie = p.getInt("serie", 0);
                        String texte = serie > 0
                                ? p.getString("q_serie", "").replace("{n}", String.valueOf(serie)).replace("{s}", serie > 1 ? "s" : "")
                                : p.getString("q_neuf", "");
                        Notifier.poster(c, 1001, p.getString("q_titre", "L'Arène des Maths"), texte);
                        p.edit().putString("q_derniere", auj).apply();
                    }
                    Rappels.planifierQuotidien(c);     // prochain passage : demain à l'heure choisie
                }
            } else if ("unique".equals(type) && ok) {
                String titre = entree.getString("titre");
                String texte = entree.getString("texte");
                Notifier.poster(c, entree.getInt("nid", 2000), titre == null ? "L'Arène des Maths" : titre, texte == null ? "" : texte);
            }
        } catch (Throwable t) {
            // un rappel raté ne doit jamais faire planter l'application
        }
        return Result.success();
    }
}
