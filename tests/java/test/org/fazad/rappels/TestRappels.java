package org.fazad.rappels;

import android.content.Context;
import android.content.SharedPreferences;
import androidx.core.app.NotificationManagerCompat;
import androidx.work.*;
import com.sun.net.httpserver.HttpServer;
import java.net.InetSocketAddress;
import java.util.*;
import java.util.concurrent.atomic.*;

public class TestRappels {
    static int echecs = 0;
    static void ok(boolean c, String m) { if (!c) { echecs++; System.out.println("ÉCHEC : " + m); } else System.out.println("ok    : " + m); }
    static Calendar a(int jour, int h, int mi) { Calendar c = Calendar.getInstance(); c.set(2026, Calendar.DECEMBER, jour, h, mi, 0); c.set(Calendar.MILLISECOND, 0); return c; }
    static int nb() { return NotificationManagerCompat.POSTEES.size(); }
    static Object[] der() { return NotificationManagerCompat.POSTEES.get(nb() - 1); }
    static void raz() { NotificationManagerCompat.POSTEES.clear(); }
    static String auj(Calendar c) { return new java.text.SimpleDateFormat("yyyy-MM-dd", Locale.US).format(c.getTime()); }

    public static void main(String[] args) throws Exception {
        // ------------------------------------------------------------ rappel quotidien : répétitions
        Context c = new Context(); SharedPreferences p = Rappels.prefs(c);
        String S = "Série {n} jour{s} (1)\u001fSérie {n} jour{s} (2)\u001fSérie {n} jour{s} (3, dernier)";
        Rappels.quotidien(c, 18, 0, 3, "L'Arène des Maths", S, "Neuf 1\u001fNeuf 2");
        ok(p.getInt("q_rep", 0) == 3 && WorkManager.PLANIFIE.get("mq_quotidien").data.getInt("k", -1) == 0, "quotidien : 3 répétitions, première planifiée (k=0)");
        p.edit().putInt("serie", 5).apply();
        Calendar t = a(10, 18, 0);
        RappelWorker.traiter(c, WorkManager.PLANIFIE.get("mq_quotidien").data, p, t.getTimeInMillis());
        ok(nb() == 1 && der()[1].equals("mq_quotidien") && der()[3].toString().equals("Série 5 jours (1)"), "k=0 : notification « série 5 jours » dans le canal du défi du jour");
        WorkRequest suiv = WorkManager.PLANIFIE.get("mq_quotidien");
        ok(suiv.data.getInt("k", -1) == 1 && suiv.delai == 3600000L, "puis k=1 planifié une heure plus tard");
        t = a(10, 19, 0); RappelWorker.traiter(c, suiv.data, p, t.getTimeInMillis());
        ok(nb() == 2 && der()[3].toString().equals("Série 5 jours (2)"), "k=1 : 2e rappel (texte différent)");
        t = a(10, 20, 0); RappelWorker.traiter(c, WorkManager.PLANIFIE.get("mq_quotidien").data, p, t.getTimeInMillis());
        ok(nb() == 3 && der()[3].toString().equals("Série 5 jours (3, dernier)") && WorkManager.PLANIFIE.get("mq_quotidien").data.getInt("k", -1) == 0, "k=2 : dernier rappel, puis retour au lendemain (k=0)");
        // mission faite entre deux répétitions : plus rien, et on replanifie demain
        raz(); Rappels.quotidien(c, 18, 0, 3, "T", S, "N"); p.edit().putString("fait", "2026-12-11").putString("q_derniere", "").apply();
        t = a(11, 18, 0); RappelWorker.traiter(c, WorkManager.PLANIFIE.get("mq_quotidien").data, p, t.getTimeInMillis());
        ok(nb() == 0 && WorkManager.PLANIFIE.get("mq_quotidien").data.getInt("k", -1) == 0, "mission faite : aucune notification, rappel de demain gardé");
        // trop tard : pas de répétition après 21 h 30
        raz(); p.edit().putString("fait", "").apply();
        Rappels.quotidien(c, 21, 0, 3, "T", S, "N"); t = a(12, 21, 0);
        RappelWorker.traiter(c, WorkManager.PLANIFIE.get("mq_quotidien").data, p, t.getTimeInMillis());
        ok(nb() == 1 && WorkManager.PLANIFIE.get("mq_quotidien").data.getInt("k", -1) == 0, "21 h : une notification, pas de répétition à 22 h (on reprend demain)");
        raz(); Rappels.quotidien(c, 18, 0, 3, "T", S, "N"); t = a(13, 22, 30);
        RappelWorker.traiter(c, WorkManager.PLANIFIE.get("mq_quotidien").data, p, t.getTimeInMillis());
        ok(nb() == 0, "déclenché la nuit (22 h 30) : silence");
        raz(); p.edit().putInt("serie", 0).apply(); Rappels.quotidien(c, 18, 0, 1, "T", S, "Neuf 1\u001fNeuf 2"); t = a(14, 18, 0);
        RappelWorker.traiter(c, WorkManager.PLANIFIE.get("mq_quotidien").data, p, t.getTimeInMillis());
        ok(nb() == 1 && der()[3].toString().equals("Neuf 1") && WorkManager.PLANIFIE.get("mq_quotidien").data.getInt("k", -1) == 0, "sans série : texte « neuf », 1 répétition = pas de suite");
        Rappels.quotidien(c, 18, 0, 99, "T", S, "N"); ok(p.getInt("q_rep", 0) == 5, "répétitions bornées à 5");

        // ------------------------------------------------------------ reconnexion
        c = new Context(); p = Rappels.prefs(c); raz();
        t = a(20, 17, 0); long now = t.getTimeInMillis(); long J = 24L * 3600_000L;
        p.edit().putLong("ouverte", now - 2 * J - 3600_000L).apply();                            // sans compte : repère = dernière ouverture
        VeilleWorker.reconnexion(c, p, now, t);
        ok(nb() == 1 && der()[1].equals("mq_retour") && der()[3].toString().startsWith("2 jours sans te voir"), "2 jours sans jouer : rappel de reconnexion (canal « Reconnexion »)");
        VeilleWorker.reconnexion(c, p, now + 20 * 60_000L, a(20, 17, 20));
        ok(nb() == 1, "même absence : pas de second message le même jour");
        VeilleWorker.reconnexion(c, p, now + J, a(21, 17, 0));
        ok(nb() == 2 && der()[3].toString().startsWith("3 jours déjà"), "le lendemain (3 jours) : nouveau jalon, message plus insistant");
        raz(); c = new Context(); p = Rappels.prefs(c);
        p.edit().putLong("ouverte", now - 3 * J - 3600_000L).apply(); VeilleWorker.reconnexion(c, p, now, a(20, 10, 0)); ok(nb() == 0, "le matin (avant 16 h) : on attend l'après-midi");
        VeilleWorker.reconnexion(c, p, now, a(20, 22, 0)); ok(nb() == 0, "après 21 h 30 : silence");
        p.edit().putLong("ouverte", now - 3600_000L).apply(); p.edit().putLong("r_ref", 0).apply(); VeilleWorker.reconnexion(c, p, now, t); ok(nb() == 0, "il vient d'ouvrir l'application : rien");
        p.edit().putLong("ouverte", now - 5 * J - 60_000L).putBoolean("t_retour", false).apply(); VeilleWorker.reconnexion(c, p, now, t); ok(nb() == 0, "type « Reconnexion » désactivé : rien");
        p.edit().putBoolean("t_retour", true).putString("v_jeton", "jeton").putLong("connecte", now - 4 * J).putLong("ouverte", now - 5 * 3600_000L).apply();
        VeilleWorker.reconnexion(c, p, now, t); ok(nb() == 1 && der()[3].toString().startsWith("Pense à te connecter à Internet"), "avec compte, app ouverte hier mais jamais connectée : « connecte-toi à Internet »");
        ok(VeilleWorker.jalonAtteint(0) == 0 && VeilleWorker.jalonAtteint(1) == 1 && VeilleWorker.jalonAtteint(4) == 3 && VeilleWorker.jalonAtteint(8) == 7 && VeilleWorker.jalonAtteint(31) == 30 && VeilleWorker.jalonAtteint(45) == 44 && VeilleWorker.jalonAtteint(60) == 58, "jalons : 1,2,3,5,7,10,14,21,30 puis toutes les 2 semaines");

        // ------------------------------------------------------------ opportunité (trophée à portée de main)
        c = new Context(); p = Rappels.prefs(c); raz();
        Rappels.opportunite(c, "L'Arène des Maths", "Plus que 2 flashs pour le trophée « 25 flashs » ! +5 RP 🏅", 17, false, "flash25:2");
        t = a(22, 16, 0); VeilleWorker.opportunite(c, p, t.getTimeInMillis(), t); ok(nb() == 0, "avant l'heure habituelle de jeu (17 h) : rien");
        t = a(22, 17, 30); VeilleWorker.opportunite(c, p, t.getTimeInMillis(), t); ok(nb() == 1 && der()[1].equals("mq_trophees"), "à l'heure habituelle : notification (canal « Trophées »)");
        t = a(22, 20, 30); VeilleWorker.opportunite(c, p, t.getTimeInMillis(), t); ok(nb() == 1, "pas deux fois le même jour");
        t = a(23, 18, 0); VeilleWorker.opportunite(c, p, t.getTimeInMillis(), t); ok(nb() == 1, "même situation (même clé) : pas répété le lendemain");
        Rappels.opportunite(c, "T", "Plus que 1 flash pour le trophée « 25 flashs » !", 17, false, "flash25:1");
        t = a(23, 18, 0); VeilleWorker.opportunite(c, p, t.getTimeInMillis(), t); ok(nb() == 2, "situation qui change (plus que 1) : nouveau message");
        if (nb() != 2) System.out.println("   diag: o_jour=" + p.getString("o_jour","") + " o_cle=" + p.getString("o_cle","") + " derniere=" + p.getString("o_derniere_cle","") + " o_jours=" + p.getString("o_jours","") + " promo=" + p.getString("p_promo_jour","") + "/" + p.getInt("p_promo_n",0) + " der=" + (t.getTimeInMillis()-p.getLong("p_der_promo",0))/3600000.0 + "h");
        Rappels.opportunite(c, "T", "Valide un défi aujourd'hui : plus que 1 jour pour la Série de 7 🔥", 17, true, "serie7:1");
        p.edit().putString("fait", "2026-12-24").apply(); t = a(24, 18, 0); VeilleWorker.opportunite(c, p, t.getTimeInMillis(), t); ok(nb() == 2, "« valide un défi aujourd'hui » alors que c'est déjà fait : rien");
        p.edit().putString("fait", "").apply(); VeilleWorker.opportunite(c, p, t.getTimeInMillis(), t); ok(nb() == 3, "mission pas faite : le message de série part");
        Rappels.opportunite(c, "T", "autre 1", 17, false, "x1"); t = a(25, 18, 0); VeilleWorker.opportunite(c, p, t.getTimeInMillis(), t); ok(nb() == 4, "4e message de la semaine");
        Rappels.opportunite(c, "T", "autre 2", 17, false, "x2"); t = a(26, 18, 0); VeilleWorker.opportunite(c, p, t.getTimeInMillis(), t); ok(nb() == 4, "plafond : 4 messages « trophée » par semaine au maximum");
        c = new Context(); p = Rappels.prefs(c); raz();
        Rappels.opportunite(c, "T", "Plus que 1", 17, false, "k1"); p.edit().putString("p_promo_jour", "2026-12-22").putInt("p_promo_n", 2).apply(); t = a(22, 18, 0);
        VeilleWorker.opportunite(c, p, t.getTimeInMillis(), t); ok(nb() == 0, "déjà 2 messages incitatifs aujourd'hui : stop");
        p.edit().putInt("p_promo_n", 0).putLong("p_der_promo", t.getTimeInMillis() - 3600_000L).apply(); VeilleWorker.opportunite(c, p, t.getTimeInMillis(), t); ok(nb() == 0, "un rappel il y a 1 h seulement : on attend 3 h");
        p.edit().putLong("p_der_promo", 0).putLong("ouverte", t.getTimeInMillis() - 600_000L).apply(); VeilleWorker.opportunite(c, p, t.getTimeInMillis(), t); ok(nb() == 0, "l'élève joue en ce moment (ouvert il y a 10 min) : on ne le relance pas");

        // ------------------------------------------------------------ réseau : défis, messages, 👍, solutions
        final AtomicInteger appels = new AtomicInteger(); final AtomicReference<String> reponse = new AtomicReference<>(""); final AtomicReference<String> dernierChemin = new AtomicReference<>("");
        HttpServer srv = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
        srv.createContext("/", ex -> { appels.incrementAndGet(); dernierChemin.set(ex.getRequestURI().toString() + "|" + ex.getRequestHeaders().getFirst("Authorization"));
            byte[] b = reponse.get().getBytes("UTF-8"); ex.sendResponseHeaders(200, b.length); ex.getResponseBody().write(b); ex.close(); });
        srv.start(); String url = "http://127.0.0.1:" + srv.getAddress().getPort() + "/";
        c = new Context(); p = Rappels.prefs(c); raz(); WorkManager.PLANIFIE.clear();
        Rappels.veille(c, url, "TOK"); ok(WorkManager.PLANIFIE.get("mq_veille") != null && ((PeriodicWorkRequest) WorkManager.PLANIFIE.get("mq_veille")).periode == 15 && WorkManager.ANNULE.contains("mq_verif"), "veille : toutes les 15 min ; l'ancienne surveillance 6 h est annulée");
        reponse.set("{\"status\":\"success\",\"maintenant\":1000.5,\"duels\":[{\"id\":7,\"de\":\"Omar\",\"expire_dans\":600}],\"messages\":{\"n\":3,\"dernier_id\":10,\"titre\":\"Annonce\"},"
                + "\"votes\":[{\"id\":1,\"titre\":\"Eau\",\"n\":4,\"ts\":900.0}],\"solutions\":[{\"id\":5,\"statut\":\"retenu\",\"titre\":\"Eau\"}]}");
        t = a(22, 15, 0); now = t.getTimeInMillis();
        VeilleWorker.reseau(c, p, now, t);
        ok(appels.get() == 1 && dernierChemin.get().equals("/api/notifs/etat?msg=0&votes=0|Bearer TOK"), "1er passage : un seul appel, jeton envoyé, curseurs à zéro");
        ok(nb() == 1 && der()[1].equals("mq_duels") && der()[2].toString().equals("⚔️ Omar te défie !") && der()[3].toString().contains("10 minutes"), "1er passage : le défi reçu est signalé tout de suite (il ne dure que 15 min)");
        ok(p.getLong("n_msg", -1) == 10 && p.getString("n_vote", "").equals("1000.5"), "1er passage : messages et 👍 déjà existants = repère silencieux (pas de rafale d'anciennes notifications)");
        VeilleWorker.reseau(c, p, now + 5 * 60_000L, a(22, 15, 5)); ok(appels.get() == 1, "5 min plus tard : pas de nouvel appel (économie de batterie et de serveur)");
        // 2e passage (15 min) : même duel + nouveau message + nouveau 👍 + solution vérifiée
        reponse.set("{\"status\":\"success\",\"maintenant\":2000.5,\"duels\":[{\"id\":7,\"de\":\"Omar\",\"expire_dans\":100},{\"id\":8,\"de\":\"Lina\",\"expire_dans\":840}],\"messages\":{\"n\":2,\"dernier_id\":12,\"titre\":\"\"},"
                + "\"votes\":[{\"id\":1,\"titre\":\"Eau\",\"n\":2,\"ts\":1500.25}],\"solutions\":[{\"id\":5,\"statut\":\"retenu\",\"titre\":\"Eau\"},{\"id\":6,\"statut\":\"verifie\",\"titre\":\"Marché\"}]}");
        raz(); long t2 = now + 15 * 60_000L; Calendar c2 = a(22, 15, 15); VeilleWorker.reseau(c, p, t2, c2);
        List<String> canaux = new ArrayList<>(); for (Object[] o : NotificationManagerCompat.POSTEES) canaux.add((String) o[1]);
        ok(canaux.size() == 4 && canaux.contains("mq_duels") && canaux.contains("mq_messages") && canaux.contains("mq_votes") && canaux.contains("mq_solutions"), "2e passage : défi, message, 👍 et solution, chacun dans son canal → " + canaux);
        int duels = 0; for (Object[] o : NotificationManagerCompat.POSTEES) if (o[1].equals("mq_duels")) duels++;
        ok(duels == 1 && NotificationManagerCompat.POSTEES.stream().anyMatch(o -> o[2].toString().equals("⚔️ Lina te défie !")), "le défi d'Omar (déjà signalé) n'est pas répété, seul celui de Lina l'est");
        ok(NotificationManagerCompat.POSTEES.stream().anyMatch(o -> o[3].toString().equals("Ta solution « Eau » a reçu 2 nouveaux 👍")), "texte des 👍 : « Ta solution « Eau » a reçu 2 nouveaux 👍 »");
        ok(NotificationManagerCompat.POSTEES.stream().anyMatch(o -> o[2].toString().equals("📩 2 nouveaux messages")), "texte des messages : « 2 nouveaux messages »");
        ok(NotificationManagerCompat.POSTEES.stream().anyMatch(o -> o[3].toString().startsWith("✅ Ta solution « Marché » a été vérifiée")), "solution vérifiée annoncée (l'ancienne, déjà connue, non)");
        ok(p.getLong("n_msg", -1) == 12 && p.getString("n_vote", "").equals("1500.25"), "curseurs avancés après notification");
        // 3e passage : nouveaux 👍 trop tôt (< 30 min) -> gardés pour plus tard
        reponse.set("{\"status\":\"success\",\"maintenant\":2100.0,\"duels\":[],\"messages\":{\"n\":1,\"dernier_id\":13,\"titre\":\"Salut\"},\"votes\":[{\"id\":1,\"titre\":\"Eau\",\"n\":1,\"ts\":1600.0}],\"solutions\":[]}");
        raz(); long t3 = t2 + 14 * 60_000L; VeilleWorker.reseau(c, p, t3, a(22, 15, 29));
        ok(nb() == 0 && p.getString("n_vote", "").equals("1500.25") && p.getLong("n_msg", 0) == 12, "14 min après : message (< 15 min) et 👍 (< 30 min) regroupés → rien, curseurs gardés (ils partiront plus tard, sans perte)");
        long t4 = t3 + 17 * 60_000L; VeilleWorker.reseau(c, p, t4, a(22, 15, 46));
        List<String> c4 = new ArrayList<>(); for (Object[] o : NotificationManagerCompat.POSTEES) c4.add((String) o[1]);
        ok(nb() == 2 && c4.contains("mq_messages") && c4.contains("mq_votes") && NotificationManagerCompat.POSTEES.stream().anyMatch(o -> o[3].toString().equals("Salut")), "31 min après : le message (avec son titre) ET le 👍 gardé partent, rien n'a été perdu");
        long t5 = t4 + 14 * 60_000L; VeilleWorker.reseau(c, p, t5, a(22, 16, 0));
        ok(nb() == 2, "et ils ne sont pas répétés au passage suivant");
        // la nuit : rien ne part, rien ne se perd
        reponse.set("{\"status\":\"success\",\"maintenant\":3000.0,\"duels\":[{\"id\":9,\"de\":\"Sara\",\"expire_dans\":800}],\"messages\":{\"n\":1,\"dernier_id\":14,\"titre\":\"Nuit\"},\"votes\":[{\"id\":1,\"titre\":\"Eau\",\"n\":3,\"ts\":2900.0}],\"solutions\":[{\"id\":9,\"statut\":\"refuse\",\"titre\":\"X\"}]}");
        raz(); long t6 = t5 + 3 * 3600_000L; VeilleWorker.reseau(c, p, t6, a(22, 23, 0));
        ok(nb() == 0 && p.getLong("n_msg", 0) == 13 && !p.getStringSet("v_vus", new HashSet<>()).contains("9:refuse"), "23 h : aucune notification, et rien n'est marqué comme vu");
        VeilleWorker.reseau(c, p, t6 + 9 * 3600_000L, a(23, 8, 30));
        ok(nb() == 4 || nb() == 3, "le lendemain à 8 h 30 : tout part (défi " + (nb()) + " notifications)");
        // types désactivés : on avance sans bruit
        p.edit().putBoolean("t_vote", false).putBoolean("t_message", false).apply();
        reponse.set("{\"status\":\"success\",\"maintenant\":4000.0,\"duels\":[],\"messages\":{\"n\":1,\"dernier_id\":20,\"titre\":\"x\"},\"votes\":[{\"id\":1,\"titre\":\"Eau\",\"n\":1,\"ts\":3900.0}],\"solutions\":[]}");
        raz(); VeilleWorker.reseau(c, p, t6 + 25 * 3600_000L, a(24, 10, 0));
        ok(nb() == 0 && p.getLong("n_msg", 0) == 20 && p.getString("n_vote", "").equals("3900.0"), "types coupés par l'élève : silence, et les curseurs avancent (pas de rafale s'il les réactive)");
        // serveur en panne / réponse invalide : aucun plantage
        reponse.set("pas du json"); VeilleWorker.reseau(c, p, t6 + 40 * 3600_000L, a(25, 10, 0)); ok(true, "réponse invalide : aucun plantage");
        srv.stop(0);
        ok(echecs == 0, "TOUS LES TESTS JAVA PASSENT");
        System.exit(echecs == 0 ? 0 : 1);
    }
}
