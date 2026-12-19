package org.fazad.rappels;

import android.content.Context;
import android.content.SharedPreferences;

import androidx.annotation.NonNull;
import androidx.work.Data;
import androidx.work.Worker;
import androidx.work.WorkerParameters;

import java.util.Calendar;

/** Exécuté par WorkManager à l'heure prévue, même si l'application est fermée : rappel quotidien (avec répétitions) et rappels d'échéance. */
public class RappelWorker extends Worker {

    public RappelWorker(@NonNull Context contexte, @NonNull WorkerParameters parametres) {
        super(contexte, parametres);
    }

    /** Jamais de notification la nuit ni trop tôt : entre 8 h 00 et 21 h 30 seulement. */
    static boolean heureAcceptable(Calendar maintenant) {
        return Politique.fenetre(maintenant);
    }

    /** Texte de la répétition k : le dernier texte sert pour toutes les suivantes. */
    static String texteNumero(String textes, int k) {
        if (textes == null || textes.isEmpty()) return "";
        String[] t = textes.split("\u001f");
        return t[Math.min(k, t.length - 1)];
    }

    @NonNull
    @Override
    public Result doWork() {
        Context c = getApplicationContext();
        try {
            SharedPreferences p = c.getSharedPreferences(Rappels.PREFS, Context.MODE_PRIVATE);
            traiter(c, getInputData(), p, System.currentTimeMillis());
        } catch (Throwable t) {
            // un rappel raté ne doit jamais faire planter l'application
        }
        return Result.success();
    }

    /** Toute la logique, avec l'heure en paramètre (pour pouvoir la tester). */
    static void traiter(Context c, Data entree, SharedPreferences p, long maintenantMs) {
        String type = entree.getString("type");
        Calendar maintenant = Calendar.getInstance();
        maintenant.setTimeInMillis(maintenantMs);
        boolean ok = heureAcceptable(maintenant);
        if ("quotidien".equals(type)) {
            if (p.getBoolean("q_actif", false)) {
                int k = entree.getInt("k", 0);
                int rep = Math.max(1, p.getInt("q_rep", 1));
                String auj = new java.text.SimpleDateFormat("yyyy-MM-dd", java.util.Locale.US).format(maintenant.getTime());
                boolean fait = auj.equals(p.getString("fait", ""));
                String cle = auj + "#" + k;
                if (ok && !fait && !cle.equals(p.getString("q_derniere", ""))) {
                    int serie = p.getInt("serie", 0);
                    String texte = serie > 0
                            ? texteNumero(p.getString("q_serie", ""), k).replace("{n}", String.valueOf(serie)).replace("{s}", serie > 1 ? "s" : "")
                            : texteNumero(p.getString("q_neuf", ""), k);
                    Notifier.poster(c, 1001, "quotidien", p.getString("q_titre", "L'Arène des Maths"), texte);
                    p.edit().putString("q_derniere", cle).apply();
                    Politique.marquer(p, "promo", maintenantMs);
                }
                // la répétition suivante : une heure plus tard, seulement s'il reste des répétitions, que la mission n'est pas faite et qu'il n'est pas trop tard
                Calendar suivante = Calendar.getInstance();
                suivante.setTimeInMillis(maintenantMs + Rappels.REPETITION_MS);
                if (!fait && k + 1 < rep && Politique.fenetre(suivante) && suivante.get(Calendar.DAY_OF_YEAR) == maintenant.get(Calendar.DAY_OF_YEAR)) {
                    Rappels.planifierQuotidien(c, k + 1, Rappels.REPETITION_MS);
                } else {
                    Rappels.planifierQuotidien(c, 0, -1);          // prochain passage : demain à l'heure choisie
                }
            }
        } else if ("unique".equals(type) && ok) {
            String titre = entree.getString("titre");
            String texte = entree.getString("texte");
            Notifier.poster(c, entree.getInt("nid", 2000), "echeance", titre == null ? "L'Arène des Maths" : titre, texte == null ? "" : texte);
        }
    }
}
