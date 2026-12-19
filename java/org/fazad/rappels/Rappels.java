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
 * Point d'entrée appelé depuis Python (pyjnius). Tout passe par WorkManager : les notifications survivent à la fermeture de
 * l'application, au redémarrage du téléphone et au mode économie d'énergie (l'heure peut glisser de quelques minutes).
 *
 * Types de notifications :
 *   quotidien  rappel du défi du jour à l'heure choisie, répété N fois (espacé d'une heure) tant que la mission n'est pas faite
 *   opp        un trophée ou une récompense est à portée de main (au « bon moment » : l'heure où l'élève joue d'habitude)
 *   retour     rappel de se connecter après 1, 2, 3… jours sans connexion
 *   duel       un joueur te défie           message   nouveau message dans la boîte        vote   quelqu'un a mis un 👍
 *   solution   une solution partagée est vérifiée, retenue ou refusée            echeance   fin conseillée d'un grand défi
 * Seul le rappel quotidien a une heure à régler ; les autres arrivent au bon moment, avec les règles de Politique.java.
 */
public class Rappels {
    static final String PREFS = "mq_rappels";
    static final String TRAVAIL_QUOTIDIEN = "mq_quotidien";
    static final String TRAVAIL_VERIF = "mq_verif";         // ancien nom (surveillance toutes les 6 h) : annulé à la mise à jour
    static final String TRAVAIL_VEILLE = "mq_veille";
    static final long REPETITION_MS = 60L * 60_000L;       // une heure entre deux répétitions du rappel quotidien
    private static final long MARGE_MS = 60_000L;

    private Rappels() {}

    static SharedPreferences prefs(Context c) {
        return c.getSharedPreferences(PREFS, Context.MODE_PRIVATE);
    }

    static String aujourdhui() {
        return new SimpleDateFormat("yyyy-MM-dd", Locale.US).format(new Date());
    }

    /** Date (aaaa-mm-jj) d'un instant donné : toute la logique des notifications dérive de l'heure qu'on lui passe, jamais de l'horloge en direct. */
    static String jour(Calendar c) {
        return new SimpleDateFormat("yyyy-MM-dd", Locale.US).format(c.getTime());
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

    // ------------------------------------------------------------------ rappel quotidien (heure + nombre de répétitions)
    /**
     * Rappel quotidien à h:m, répété `rep` fois (1 à 5, une heure d'écart) tant que la mission du jour n'est pas faite.
     * textesSerie / textesNeuf : un texte par répétition, séparés par le caractère U+001F ({n} = série, {s} = « s » du pluriel).
     */
    public static void quotidien(Context c, int heure, int minute, int rep, String titre, String textesSerie, String textesNeuf) {
        int r = Math.max(1, Math.min(5, rep));
        prefs(c).edit().putBoolean("q_actif", true).putInt("q_h", heure).putInt("q_m", minute).putInt("q_rep", r)
                .putString("q_titre", titre).putString("q_serie", textesSerie).putString("q_neuf", textesNeuf).apply();
        planifierQuotidien(c, 0, -1);
    }

    /** Ancienne signature (une seule notification par soir) : conservée pour qu'une vieille version de l'application continue de marcher. */
    public static void quotidien(Context c, int heure, int minute, String titre, String texteSerie, String texteNeuf) {
        quotidien(c, heure, minute, 1, titre, texteSerie, texteNeuf);
    }

    public static void quotidienArreter(Context c) {
        prefs(c).edit().putBoolean("q_actif", false).apply();
        WorkManager.getInstance(c).cancelUniqueWork(TRAVAIL_QUOTIDIEN);
    }

    /** Programme la répétition n° k (0 = première du jour). delaiMs < 0 : à l'heure choisie (aujourd'hui ou demain). */
    static void planifierQuotidien(Context c, int k, long delaiMs) {
        SharedPreferences p = prefs(c);
        if (!p.getBoolean("q_actif", false)) return;
        long delai = delaiMs >= 0 ? delaiMs : delaiJusqua(p.getInt("q_h", 18), p.getInt("q_m", 0), System.currentTimeMillis());
        Data donnees = new Data.Builder().putString("type", "quotidien").putInt("k", k).build();
        OneTimeWorkRequest demande = new OneTimeWorkRequest.Builder(RappelWorker.class)
                .setInitialDelay(Math.max(MARGE_MS, delai), TimeUnit.MILLISECONDS).setInputData(donnees).build();
        WorkManager.getInstance(c).enqueueUniqueWork(TRAVAIL_QUOTIDIEN, ExistingWorkPolicy.REPLACE, demande);
    }

    /** L'application dit où en est l'élève : date du dernier jour réussi (vide si aucun) et série en cours. */
    public static void etat(Context c, String dateFaite, int serie) {
        prefs(c).edit().putString("fait", dateFaite == null ? "" : dateFaite).putInt("serie", serie).apply();
    }

    // ------------------------------------------------------------------ les autres types
    /** Types activés par l'élève (le rappel quotidien se règle avec quotidien / quotidienArreter). */
    public static void types(Context c, boolean opp, boolean retour, boolean duel, boolean message, boolean vote) {
        prefs(c).edit().putBoolean("t_opp", opp).putBoolean("t_retour", retour).putBoolean("t_duel", duel)
                .putBoolean("t_message", message).putBoolean("t_vote", vote).apply();
    }

    /** L'application vient d'être ouverte : repère pour « reconnexion » et pour ne pas relancer quelqu'un qui est déjà là. */
    public static void ouverte(Context c) {
        prefs(c).edit().putLong("ouverte", System.currentTimeMillis()).apply();
    }

    /** Dernier contact réussi avec le serveur (synchronisation) : repère du rappel « reconnecte-toi ». */
    public static void connecte(Context c) {
        prefs(c).edit().putLong("connecte", System.currentTimeMillis()).apply();
    }

    /** L'application a déjà montré les messages jusqu'à cet identifiant (et/ou les 👍 jusqu'à cet horodatage ; négatif = inchangé). */
    public static void curseurs(Context c, int dernierMessage, double votesTs) {
        SharedPreferences.Editor e = prefs(c).edit();
        if (dernierMessage > 0) e.putLong("n_msg", Math.max(dernierMessage, prefs(c).getLong("n_msg", -1L)));
        if (votesTs >= 0) e.putString("n_vote", String.valueOf(votesTs));
        e.apply();
    }

    /** Un trophée ou une récompense est à portée de main : message proposé à `heure` (le bon moment pour cet élève). solo : seulement si la mission n'est pas faite. */
    public static void opportunite(Context c, String titre, String texte, int heure, boolean solo, String cle) {
        prefs(c).edit().putBoolean("o_actif", true).putString("o_titre", titre == null ? "" : titre).putString("o_texte", texte == null ? "" : texte)
                .putInt("o_heure", Math.max(8, Math.min(21, heure))).putBoolean("o_solo", solo).putString("o_cle", cle == null ? "" : cle).apply();
    }

    public static void opportuniteArreter(Context c) {
        prefs(c).edit().putBoolean("o_actif", false).apply();
    }

    // ------------------------------------------------------------------ rappel unique (échéance d'un grand défi)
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

    // ------------------------------------------------------------------ veille (toutes les 15 min, le minimum d'Android)
    /**
     * Surveillance en arrière-plan : règles locales (reconnexion, trophée à portée) et, si l'élève a un compte et du réseau, un seul appel léger
     * au serveur pour savoir s'il y a un défi reçu, un message, un 👍 ou une solution vérifiée. url/jeton peuvent être vides (pas de compte).
     */
    public static void veille(Context c, String url, String jeton) {
        prefs(c).edit().putString("v_url", url == null ? "" : url).putString("v_jeton", jeton == null ? "" : jeton).apply();
        WorkManager.getInstance(c).cancelUniqueWork(TRAVAIL_VERIF);          // l'ancienne surveillance (6 h) est remplacée
        PeriodicWorkRequest demande = new PeriodicWorkRequest.Builder(VeilleWorker.class, 15, TimeUnit.MINUTES).build();
        WorkManager.getInstance(c).enqueueUniquePeriodicWork(TRAVAIL_VEILLE, ExistingPeriodicWorkPolicy.KEEP, demande);
    }

    public static void veilleArreter(Context c) {
        prefs(c).edit().putString("v_jeton", "").apply();
        WorkManager.getInstance(c).cancelUniqueWork(TRAVAIL_VEILLE);
        WorkManager.getInstance(c).cancelUniqueWork(TRAVAIL_VERIF);
    }

    /** Anciens noms (version précédente de l'application). */
    public static void verif(Context c, String url, String jeton) {
        veille(c, url, jeton);
    }

    public static void verifArreter(Context c) {
        veilleArreter(c);
    }

    /** Désactive tout : rappel quotidien, veille. (Les rappels uniques sont annulés par leur nom.) */
    public static void toutArreter(Context c) {
        quotidienArreter(c);
        opportuniteArreter(c);
        veilleArreter(c);
    }
}
