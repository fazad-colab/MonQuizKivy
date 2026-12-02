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
import java.util.HashSet;
import java.util.Set;

/**
 * Toutes les 6 h (avec Internet) : demande au serveur le statut des solutions partagées et prévient l'élève quand l'une
 * d'elles est vérifiée, retenue ou refusée. Au tout premier passage, on mémorise l'état sans rien afficher.
 */
public class VerifWorker extends Worker {

    public VerifWorker(@NonNull Context contexte, @NonNull WorkerParameters parametres) {
        super(contexte, parametres);
    }

    static String message(String statut, String titre) {
        if ("verifie".equals(statut)) return "✅ Ta solution « " + titre + " » a été vérifiée ! Ouvre l'application pour récupérer ta récompense.";
        if ("retenu".equals(statut)) return "⭐ Ta solution « " + titre + " » est sur le mur des solutions !";
        return "Ta solution « " + titre + " » n'a pas été retenue : lis le motif dans l'application.";
    }

    @NonNull
    @Override
    public Result doWork() {
        Context c = getApplicationContext();
        HttpURLConnection cx = null;
        try {
            SharedPreferences p = c.getSharedPreferences(Rappels.PREFS, Context.MODE_PRIVATE);
            String url = p.getString("v_url", "");
            String jeton = p.getString("v_jeton", "");
            if (url.isEmpty() || jeton.isEmpty()) return Result.success();
            cx = (HttpURLConnection) URI.create(url + (url.endsWith("/") ? "" : "/") + "api/defis/mes_soumissions").toURL().openConnection();
            cx.setConnectTimeout(10000);
            cx.setReadTimeout(10000);
            cx.setRequestProperty("Authorization", "Bearer " + jeton);
            cx.setRequestProperty("Accept", "application/json");
            if (cx.getResponseCode() != 200) return Result.success();      // session expirée, serveur en panne… : on réessaiera
            StringBuilder corps = new StringBuilder();
            BufferedReader lecteur = new BufferedReader(new InputStreamReader(cx.getInputStream(), "UTF-8"));
            String ligne;
            while ((ligne = lecteur.readLine()) != null) corps.append(ligne);
            lecteur.close();
            JSONArray liste = new JSONObject(corps.toString()).getJSONArray("soumissions");
            Set<String> vus = new HashSet<String>(p.getStringSet("v_vus", new HashSet<String>()));
            boolean initialise = p.getBoolean("v_init", false);
            boolean change = false;
            for (int i = 0; i < liste.length(); i++) {
                JSONObject s = liste.getJSONObject(i);
                String statut = s.optString("statut");
                if (!"verifie".equals(statut) && !"retenu".equals(statut) && !"refuse".equals(statut)) continue;
                String cle = s.optInt("id") + ":" + statut;
                if (vus.contains(cle)) continue;
                vus.add(cle);
                change = true;
                if (initialise) Notifier.poster(c, 3000 + Math.abs(s.optInt("id") % 900), "L'Arène des Maths", message(statut, s.optString("titre")));
            }
            if (change || !initialise) p.edit().putStringSet("v_vus", vus).putBoolean("v_init", true).apply();
        } catch (Throwable t) {
            // réseau coupé, réponse inattendue… : rien à faire, prochain passage dans 6 h
        } finally {
            if (cx != null) cx.disconnect();
        }
        return Result.success();
    }
}
