package org.fazad.rappels;

import android.content.Context;
import android.content.SharedPreferences;

import androidx.work.Constraints;
import androidx.work.Data;
import androidx.work.ExistingPeriodicWorkPolicy;
import androidx.work.ExistingWorkPolicy;
import androidx.work.NetworkType;
import androidx.work.OneTimeWorkRequest;
import androidx.work.PeriodicWorkRequest;
import androidx.work.WorkManager;

import java.text.SimpleDateFormat;
import java.util.Calendar;
import java.util.Date;
import java.util.Locale;
import java.util.concurrent.TimeUnit;

/**
 * Point d'entrée appelé depuis Python (pyjnius). Tout passe par WorkManager : les rappels survivent à la fermeture de
 * l'application, au redémarrage du téléphone et au mode économie d'énergie (l'heure peut glisser de quelques minutes).
 */
public class Rappels {
    static final String PREFS = "mq_rappels";
    static final String TRAVAIL_QUOTIDIEN = "mq_quotidien";
    static final String TRAVAIL_VERIF = "mq_verif";
    private static final long MARGE_MS = 60_000L;

    private Rappels() {}

    private static SharedPreferences prefs(Context c) {
        return c.getSharedPreferences(PREFS, Context.MODE_PRIVATE);
    }

    static String aujourdhui() {
        return new SimpleDateFormat("yyyy-MM-dd", Locale.US).format(new Date());
    }

    /** Délai en ms jusqu'à la prochaine occurrence de h:m (toujours dans le futur, au moins une minute plus tard). */
    static long delaiJusqua(int heure, int minute, long maintenant) {
        Calendar cible = Calendar.getInstance();
        cible.setTimeInMillis(maintenant);
        cible.set(Calendar.HOUR_OF_DAY, heure);
        cible.set(Calendar.MINUTE, minute);
        cible.set(Calendar.SECOND, 0);
        cible.set(Calendar.MILLISECOND, 0);
        while (cible.getTimeInMillis() - maintenant < MARGE_MS) {
            cible.add(Calendar.DAY_OF_YEAR, 1);
        }
        return cible.getTimeInMillis() - maintenant;
    }

    /** Rappel quotidien à h:m. N'affiche rien si la mission du jour est déjà faite. */
    public static void quotidien(Context c, int heure, int minute, String titre, String texteSerie, String texteNeuf) {
        prefs(c).edit().putBoolean("q_actif", true).putInt("q_h", heure).putInt("q_m", minute)
                .putString("q_titre", titre).putString("q_serie", texteSerie).putString("q_neuf", texteNeuf).apply();
        planifierQuotidien(c);
    }

    static void planifierQuotidien(Context c) {
        SharedPreferences p = prefs(c);
        if (!p.getBoolean("q_actif", false)) return;
        long delai = delaiJusqua(p.getInt("q_h", 18), p.getInt("q_m", 0), System.currentTimeMillis());
        Data donnees = new Data.Builder().putString("type", "quotidien").build();
        OneTimeWorkRequest demande = new OneTimeWorkRequest.Builder(RappelWorker.class)
                .setInitialDelay(delai, TimeUnit.MILLISECONDS).setInputData(donnees).build();
        WorkManager.getInstance(c).enqueueUniqueWork(TRAVAIL_QUOTIDIEN, ExistingWorkPolicy.REPLACE, demande);
    }

    /** L'application dit où en est l'élève : date du dernier jour réussi (vide si aucun) et série en cours. */
    public static void etat(Context c, String dateFaite, int serie) {
        prefs(c).edit().putString("fait", dateFaite == null ? "" : dateFaite).putInt("serie", serie).apply();
    }

    /** Rappel unique à une date précise (ex. échéance d'un grand défi). Remplace un rappel de même nom. */
    public static void unique(Context c, String nom, long quandMs, String titre, String texte) {
        long delai = Math.max(MARGE_MS, quandMs - System.currentTimeMillis());
        Data donnees = new Data.Builder().putString("type", "unique").putString("titre", titre).putString("texte", texte)
                .putInt("nid", 2000 + Math.abs(nom.hashCode() % 900)).build();
        OneTimeWorkRequest demande = new OneTimeWorkRequest.Builder(RappelWorker.class)
                .setInitialDelay(delai, TimeUnit.MILLISECONDS).setInputData(donnees).build();
        WorkManager.getInstance(c).enqueueUniqueWork("mq_u_" + nom, ExistingWorkPolicy.REPLACE, demande);
    }

    public static void annuler(Context c, String nom) {
        WorkManager.getInstance(c).cancelUniqueWork("mq_u_" + nom);
    }

    /** Surveille en arrière-plan (toutes les 6 h, avec Internet) si une solution partagée a été vérifiée, retenue ou refusée. */
    public static void verif(Context c, String url, String jeton) {
        prefs(c).edit().putString("v_url", url == null ? "" : url).putString("v_jeton", jeton == null ? "" : jeton).apply();
        Constraints contraintes = new Constraints.Builder().setRequiredNetworkType(NetworkType.CONNECTED).build();
        PeriodicWorkRequest demande = new PeriodicWorkRequest.Builder(VerifWorker.class, 6, TimeUnit.HOURS)
                .setConstraints(contraintes).build();
        WorkManager.getInstance(c).enqueueUniquePeriodicWork(TRAVAIL_VERIF, ExistingPeriodicWorkPolicy.KEEP, demande);
    }

    public static void verifArreter(Context c) {
        prefs(c).edit().putString("v_jeton", "").apply();
        WorkManager.getInstance(c).cancelUniqueWork(TRAVAIL_VERIF);
    }

    /** Désactive tout : rappel quotidien et surveillance des solutions. (Les rappels uniques sont annulés par leur nom.) */
    public static void toutArreter(Context c) {
        prefs(c).edit().putBoolean("q_actif", false).apply();
        WorkManager.getInstance(c).cancelUniqueWork(TRAVAIL_QUOTIDIEN);
        verifArreter(c);
    }
}
