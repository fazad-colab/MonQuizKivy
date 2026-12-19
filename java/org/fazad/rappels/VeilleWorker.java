package org.fazad.rappels;

import android.content.Context;
import android.content.SharedPreferences;

import androidx.annotation.NonNull;
import androidx.work.Worker;
import androidx.work.WorkerParameters;

import org.json.JSONArray;
import org.json.JSONObject;

import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.net.HttpURLConnection;
import java.net.URI;
import java.util.ArrayList;
import java.util.Calendar;
import java.util.Collections;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

/**
 * Passe toutes les 15 minutes (le minimum d'Android), même application fermée. Deux familles de règles :
 *  1. locales, sans réseau : rappel de reconnexion après 1, 2, 3… jours, et « trophée / récompense à portée de main » ;
 *  2. avec un compte : UN seul appel léger au serveur (/api/notifs/etat) pour savoir s'il y a un défi reçu, un nouveau message,
 *     un 👍 ou une solution vérifiée / retenue / refusée.
 * Les règles qui évitent d'envahir l'élève sont dans Politique.java. Un échec réseau ne fait jamais de bruit : prochain passage dans 15 min.
 */
public class VeilleWorker extends Worker {
    private static final long[] JALONS = {1, 2, 3, 5, 7, 10, 14, 21, 30};

    public VeilleWorker(@NonNull Context contexte, @NonNull WorkerParameters parametres) {
        super(contexte, parametres);
    }

    static String messageSolution(String statut, String titre) {
        if ("verifie".equals(statut)) return "✅ Ta solution « " + titre + " » a été vérifiée ! Ouvre l'application pour récupérer ta récompense.";
        if ("retenu".equals(statut)) return "⭐ Ta solution « " + titre + " » est sur le mur des solutions !";
        return "Ta solution « " + titre + " » n'a pas été retenue : lis le motif dans l'application.";
    }

    @NonNull
    @Override
    public Result doWork() {
        Context c = getApplicationContext();
        SharedPreferences p = c.getSharedPreferences(Rappels.PREFS, Context.MODE_PRIVATE);
        long now = System.currentTimeMillis();
        Calendar cal = Calendar.getInstance();
        try { reconnexion(c, p, now, cal); } catch (Throwable t) { /* jamais de plantage */ }
        try { opportunite(c, p, now, cal); } catch (Throwable t) { /* jamais de plantage */ }
        try { reseau(c, p, now, cal); } catch (Throwable t) { /* réseau coupé, réponse inattendue… : prochain passage */ }
        return Result.success();
    }

    // ------------------------------------------------------------------ 1a. reconnexion : « ça fait N jours »
    /** Plus grand repère (1, 2, 3, 5, 7, 10, 14, 21, 30 jours, puis toutes les 2 semaines) atteint après `jours` jours d'absence ; 0 si aucun. */
    static int jalonAtteint(long jours) {
        int meilleur = 0;
        for (long j : JALONS) if (jours >= j) meilleur = (int) j;
        if (jours > 30) meilleur = (int) (30 + ((jours - 30) / 14) * 14);
        return meilleur;
    }

    static String texteRetour(long jours, boolean compte, boolean utiliseHorsLigne) {
        if (compte && utiliseHorsLigne) return "Pense à te connecter à Internet : ta progression est gardée sur ton téléphone, mais pas encore sur ton compte 🌐";
        if (jours <= 1) return compte ? "Ça fait 1 jour que tu ne t'es pas connecté 🌅 Connecte-toi pour sauvegarder ta progression et découvrir les nouveaux défis."
                : "Ça fait 1 jour que tu n'es pas venu jouer 🌅 Un petit défi flash t'attend !";
        if (jours == 2) return "2 jours sans te voir ! Ta série t'attend… Un petit flash de 5 minutes suffit pour repartir 🔥";
        if (jours <= 4) return jours + " jours déjà ! De nouveaux défis, et peut-être un trophée, t'attendent 🏅";
        if (jours <= 13) return "Tu nous manques ! Ouvre l'application et reprends là où tu t'étais arrêté 💛";
        return "Ça fait " + jours + " jours… Tes défis t'attendent et ta progression est gardée. Reviens quand tu veux !";
    }

    static void reconnexion(Context c, SharedPreferences p, long now, Calendar cal) {
        if (!Politique.actif(p, "retour")) return;
        boolean compte = !p.getString("v_jeton", "").isEmpty();
        String cleRef = compte ? "connecte" : "ouverte";
        long ref = p.getLong(cleRef, 0L);
        if (ref <= 0L) {                                           // jamais enregistré (première utilisation) : on part d'aujourd'hui
            p.edit().putLong(cleRef, now).apply();
            return;
        }
        if (ref != p.getLong("r_ref", 0L)) p.edit().putLong("r_ref", ref).putInt("r_jalon", 0).apply();   // reconnecté depuis : nouvelle période d'absence
        long jours = (now - ref) / (24L * Politique.HEURE);
        int jalon = jalonAtteint(jours);
        if (jalon <= p.getInt("r_jalon", 0)) return;
        if (cal.get(Calendar.HOUR_OF_DAY) < 16 || !Politique.fenetre(cal)) return;     // en fin d'après-midi, quand l'élève est disponible
        String auj = Rappels.jour(cal);
        if (!Politique.incitatifPermis(p, now, auj)) return;
        boolean horsLigne = now - p.getLong("ouverte", 0L) < 24L * Politique.HEURE;
        Notifier.poster(c, 5000, "retour", "L'Arène des Maths", texteRetour(jours, compte, horsLigne));
        p.edit().putInt("r_jalon", jalon).apply();
        Politique.incitatifEnvoye(p, now, auj);
    }

    // ------------------------------------------------------------------ 1b. trophée / récompense à portée de main
    static void opportunite(Context c, SharedPreferences p, long now, Calendar cal) {
        if (!p.getBoolean("o_actif", false) || !Politique.actif(p, "opp")) return;
        String auj = Rappels.jour(cal);
        if (auj.equals(p.getString("o_jour", ""))) return;                                   // une fois par jour au maximum
        String cle = p.getString("o_cle", "");
        if (cle.isEmpty() || cle.equals(p.getString("o_derniere_cle", ""))) return;          // même situation déjà signalée
        if (cal.get(Calendar.HOUR_OF_DAY) < p.getInt("o_heure", 17) || !Politique.fenetre(cal)) return;   // pas avant l'heure où l'élève joue d'habitude
        if (p.getBoolean("o_solo", false) && auj.equals(p.getString("fait", ""))) return;    // « valide un défi aujourd'hui » n'a plus de sens
        // au plus 4 par semaine
        Calendar limite = (Calendar) cal.clone();
        limite.add(Calendar.DAY_OF_YEAR, -7);
        String debut = new java.text.SimpleDateFormat("yyyy-MM-dd", java.util.Locale.US).format(limite.getTime());
        List<String> jours = new ArrayList<String>();
        for (String j : p.getString("o_jours", "").split(",")) if (!j.isEmpty() && j.compareTo(debut) > 0) jours.add(j);
        if (jours.size() >= 4) return;
        if (!Politique.incitatifPermis(p, now, auj)) return;
        String texte = p.getString("o_texte", "");
        if (texte.isEmpty()) return;
        Notifier.poster(c, 5100, "opp", p.getString("o_titre", "L'Arène des Maths"), texte);
        jours.add(auj);
        StringBuilder sb = new StringBuilder();
        for (int i = 0; i < jours.size(); i++) sb.append(i > 0 ? "," : "").append(jours.get(i));
        p.edit().putString("o_jour", auj).putString("o_derniere_cle", cle).putString("o_jours", sb.toString()).apply();
        Politique.incitatifEnvoye(p, now, auj);
    }

    // ------------------------------------------------------------------ 2. un seul appel au serveur
    static JSONObject appeler(String url, String chemin, String jeton) {
        HttpURLConnection cx = null;
        try {
            cx = (HttpURLConnection) URI.create(url + (url.endsWith("/") ? "" : "/") + chemin).toURL().openConnection();
            cx.setConnectTimeout(10000);
            cx.setReadTimeout(10000);
            cx.setRequestProperty("Authorization", "Bearer " + jeton);
            cx.setRequestProperty("Accept", "application/json");
            if (cx.getResponseCode() != 200) return null;          // session expirée, serveur en panne… : on réessaiera
            StringBuilder corps = new StringBuilder();
            BufferedReader lecteur = new BufferedReader(new InputStreamReader(cx.getInputStream(), "UTF-8"));
            String ligne;
            while ((ligne = lecteur.readLine()) != null) corps.append(ligne);
            lecteur.close();
            return new JSONObject(corps.toString());
        } catch (Throwable t) {
            return null;
        } finally {
            if (cx != null) cx.disconnect();
        }
    }

    static void reseau(Context c, SharedPreferences p, long now, Calendar cal) throws Exception {
        String url = p.getString("v_url", "");
        String jeton = p.getString("v_jeton", "");
        if (url.isEmpty() || jeton.isEmpty()) return;
        // un défi reçu ne dure que 15 min : on interroge toutes les ~15 min si ce type est actif, sinon une fois par heure
        long intervalle = Politique.actif(p, "duel") ? 13 * Politique.MIN : 55 * Politique.MIN;
        if (now - p.getLong("w_reseau", 0L) < intervalle) return;
        p.edit().putLong("w_reseau", now).apply();                // marqué AVANT l'appel : un échec réseau ne déclenche pas une rafale d'essais
        long nMsg = p.getLong("n_msg", -1L);
        String nVote = p.getString("n_vote", "");
        JSONObject r = appeler(url, "api/notifs/etat?msg=" + Math.max(0L, nMsg) + "&votes=" + (nVote.isEmpty() ? "0" : nVote), jeton);
        if (r == null) return;
        boolean fenetre = Politique.fenetre(cal);

        // --- défis reçus (duels) : prévenu une seule fois par invitation
        JSONArray duels = r.optJSONArray("duels");
        if (duels != null && duels.length() > 0 && fenetre && Politique.actif(p, "duel")) {
            Set<String> vus = new HashSet<String>(p.getStringSet("d_vus", new HashSet<String>()));
            boolean change = false;
            for (int i = 0; i < duels.length(); i++) {
                JSONObject d = duels.getJSONObject(i);
                String id = String.valueOf(d.optInt("id"));
                if (vus.contains(id)) continue;
                int minutes = Math.max(1, d.optInt("expire_dans") / 60);
                Notifier.poster(c, 4000 + Math.abs(d.optInt("id") % 900), "duel", "⚔️ " + d.optString("de", "Un joueur") + " te défie !",
                        "Ouvre l'application dans les " + minutes + " minute" + (minutes > 1 ? "s" : "") + " pour accepter le duel.");
                vus.add(id);
                change = true;
            }
            if (change) {
                List<String> tous = new ArrayList<String>(vus);
                if (tous.size() > 60) {                                 // la mémoire des invitations déjà signalées reste petite
                    Collections.sort(tous);
                    vus = new HashSet<String>(tous.subList(tous.size() - 40, tous.size()));
                }
                p.edit().putStringSet("d_vus", vus).apply();
            }
        }

        // --- nouveaux messages
        JSONObject m = r.optJSONObject("messages");
        if (m != null) {
            long dernierId = m.optLong("dernier_id", 0L);
            int n = m.optInt("n", 0);
            if (nMsg < 0L) {
                p.edit().putLong("n_msg", dernierId).apply();           // premier passage : repère silencieux (pas de rafale d'anciens messages)
            } else if (n > 0 && !Politique.actif(p, "message")) {
                p.edit().putLong("n_msg", dernierId).apply();           // type coupé : on avance sans bruit
            } else if (n > 0 && fenetre && Politique.espace(p, "message", now, 15 * Politique.MIN)) {
                String titre = m.optString("titre", "");
                Notifier.poster(c, 4100, "message", n == 1 ? "📩 Nouveau message" : "📩 " + n + " nouveaux messages",
                        (n == 1 && !titre.isEmpty()) ? titre : "Ouvre la boîte de l'application pour les lire.");
                p.edit().putLong("n_msg", dernierId).apply();
                Politique.marquer(p, "message", now);
            }
        }

        // --- 👍 reçus
        double maintenant = r.optDouble("maintenant", now / 1000.0);
        JSONArray votes = r.optJSONArray("votes");
        if (nVote.isEmpty()) {
            p.edit().putString("n_vote", String.valueOf(maintenant)).apply();         // premier passage : repère silencieux
        } else if (votes != null && votes.length() > 0) {
            int total = 0;
            double dernier = 0;
            String titre = "";
            for (int i = 0; i < votes.length(); i++) {
                JSONObject v = votes.getJSONObject(i);
                total += v.optInt("n");
                dernier = Math.max(dernier, v.optDouble("ts", 0));
                if (i == 0) titre = v.optString("titre", "");
            }
            if (!Politique.actif(p, "vote")) {
                p.edit().putString("n_vote", String.valueOf(dernier)).apply();
            } else if (fenetre && Politique.espace(p, "vote", now, 30 * Politique.MIN)) {
                String texte = votes.length() == 1
                        ? "Ta solution « " + titre + " » a reçu " + total + (total > 1 ? " nouveaux 👍" : " nouveau 👍")
                        : "Tes solutions ont reçu " + total + " nouveaux 👍 au total";
                Notifier.poster(c, 4200, "vote", "👍 Bravo !", texte);
                p.edit().putString("n_vote", String.valueOf(dernier)).apply();
                Politique.marquer(p, "vote", now);
            }
        }

        // --- solutions partagées : vérifiée, retenue ou refusée
        JSONArray sols = r.optJSONArray("solutions");
        if (sols != null) {
            Set<String> vues = new HashSet<String>(p.getStringSet("v_vus", new HashSet<String>()));
            boolean initialise = p.getBoolean("v_init", false);
            boolean change = false;
            for (int i = 0; i < sols.length(); i++) {
                JSONObject s = sols.getJSONObject(i);
                String cle = s.optInt("id") + ":" + s.optString("statut");
                if (vues.contains(cle)) continue;
                if (initialise) {
                    if (!fenetre) continue;                                // pas la nuit : on le dira au prochain passage de la journée
                    Notifier.poster(c, 3000 + Math.abs(s.optInt("id") % 900), "solution", "L'Arène des Maths", messageSolution(s.optString("statut"), s.optString("titre")));
                }
                vues.add(cle);
                change = true;
            }
            if (change || !initialise) p.edit().putStringSet("v_vus", vues).putBoolean("v_init", true).apply();
        }
    }
}
