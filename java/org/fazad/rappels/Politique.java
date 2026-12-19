package org.fazad.rappels;

import android.content.SharedPreferences;

import java.util.Calendar;

/**
 * Règles qui font que les notifications restent utiles et jamais envahissantes. Tout est centralisé ici.
 *  - jamais avant 8 h 00 ni après 21 h 30 ;
 *  - chaque type peut être coupé par l'élève (réglage « Rappels ») ;
 *  - événements sociaux (défi reçu, message, 👍) : prévenus dès qu'ils arrivent, mais regroupés (un 👍 toutes les 30 min au plus, un message
 *    toutes les 15 min) ; un défi reçu n'est signalé qu'une fois ;
 *  - messages « incitatifs » (trophée à portée de main, reconnexion) : jamais si l'élève vient d'utiliser l'application (moins de 90 min),
 *    au plus 2 par jour, et au moins 3 h après le dernier rappel du genre.
 */
final class Politique {
    static final long MIN = 60_000L;
    static final long HEURE = 60 * MIN;

    private Politique() {}

    /** Entre 8 h 00 et 21 h 30. */
    static boolean fenetre(Calendar c) {
        int m = c.get(Calendar.HOUR_OF_DAY) * 60 + c.get(Calendar.MINUTE);
        return m >= 8 * 60 && m <= 21 * 60 + 30;
    }

    /** Le type est-il activé ? (réglage de l'élève, activé par défaut) */
    static boolean actif(SharedPreferences p, String type) {
        return p.getBoolean("t_" + type, true);
    }

    /** Écoulé depuis la dernière notification de ce type ≥ minimum ? */
    static boolean espace(SharedPreferences p, String type, long maintenant, long minimumMs) {
        return maintenant - p.getLong("p_der_" + type, 0L) >= minimumMs;
    }

    static void marquer(SharedPreferences p, String type, long maintenant) {
        p.edit().putLong("p_der_" + type, maintenant).apply();
    }

    /** Début de l'application ouverte il y a moins de 90 minutes : l'élève est déjà là, inutile de le relancer. */
    static boolean recemmentOuverte(SharedPreferences p, long maintenant) {
        return maintenant - p.getLong("ouverte", 0L) < 90 * MIN;
    }

    /** Peut-on envoyer un message incitatif (trophée, reconnexion) maintenant ? */
    static boolean incitatifPermis(SharedPreferences p, long maintenant, String aujourdhui) {
        if (recemmentOuverte(p, maintenant)) return false;
        if (maintenant - p.getLong("p_der_promo", 0L) < 3 * HEURE) return false;
        int deja = aujourdhui.equals(p.getString("p_promo_jour", "")) ? p.getInt("p_promo_n", 0) : 0;
        return deja < 2;
    }

    /** À appeler quand un message incitatif vient d'être affiché. */
    static void incitatifEnvoye(SharedPreferences p, long maintenant, String aujourdhui) {
        int deja = aujourdhui.equals(p.getString("p_promo_jour", "")) ? p.getInt("p_promo_n", 0) : 0;
        p.edit().putLong("p_der_promo", maintenant).putString("p_promo_jour", aujourdhui).putInt("p_promo_n", deja + 1).apply();
    }
}
