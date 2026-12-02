package org.fazad.scanner;

import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.graphics.Rect;
import android.util.Base64;

import com.google.android.gms.tasks.OnFailureListener;
import com.google.android.gms.tasks.OnSuccessListener;
import com.google.mlkit.vision.common.InputImage;
import com.google.mlkit.vision.text.Text;
import com.google.mlkit.vision.text.TextRecognition;
import com.google.mlkit.vision.text.TextRecognizer;
import com.google.mlkit.vision.text.latin.TextRecognizerOptions;

/**
 * Reconnaissance de texte SUR L'APPAREIL (ML Kit, modèle inclus dans l'APK : aucune connexion).
 * Python lance la lecture puis interroge resultat(id) toutes les 250 ms (pas de rappel Java → Python à gérer).
 * Le résultat est un JSON : {"w":..,"h":..,"lignes":[{"t":"..","b":[x,y,l,h],"el":[{"t":"..","b":[x,y,l,h]}]}]} ou {"erreur":"..."}.
 * Les boîtes servent à reconstruire la mise en page des maths (exposants, fractions) côté JavaScript.
 */
public class OcrMlKit {
    private static volatile String resultat = null;
    private static volatile long courant = 0;

    private OcrMlKit() {}

    static String esc(String s) {
        if (s == null) return "";
        StringBuilder b = new StringBuilder();
        for (int i = 0; i < s.length(); i++) {
            char c = s.charAt(i);
            if (c == '"') b.append("\\\"");
            else if (c == '\\') b.append("\\\\");
            else if (c == '\n') b.append("\\n");
            else if (c == '\r') b.append("\\r");
            else if (c == '\t') b.append("\\t");
            else if (c < 0x20) b.append(String.format("\\u%04x", (int) c));
            else b.append(c);
        }
        return b.toString();
    }

    static String boite(Rect r) {
        if (r == null) return "[0,0,0,0]";
        return "[" + r.left + "," + r.top + "," + r.width() + "," + r.height() + "]";
    }

    static String versJson(Text t, int w, int h) {
        StringBuilder b = new StringBuilder("{\"w\":" + w + ",\"h\":" + h + ",\"lignes\":[");
        boolean premiere = true;
        for (Text.TextBlock bloc : t.getTextBlocks()) {
            for (Text.Line l : bloc.getLines()) {
                if (!premiere) b.append(',');
                premiere = false;
                b.append("{\"t\":\"").append(esc(l.getText())).append("\",\"b\":").append(boite(l.getBoundingBox())).append(",\"el\":[");
                boolean pe = true;
                for (Text.Element e : l.getElements()) {
                    if (!pe) b.append(',');
                    pe = false;
                    b.append("{\"t\":\"").append(esc(e.getText())).append("\",\"b\":").append(boite(e.getBoundingBox())).append('}');
                }
                b.append("]}");
            }
        }
        return b.append("]}").toString();
    }

    private static void fin(long id, String json) {
        if (id == courant) resultat = json;
    }

    private static String erreur(String m) {
        return "{\"erreur\":\"" + esc(m == null ? "lecture impossible" : m) + "\"}";
    }

    /** Lance la lecture d'une image « data:image/jpeg;base64,… ». Renvoie un identifiant à passer à resultat(). */
    public static long lancer(String dataUrl) {
        final long id = ++courant;
        resultat = null;
        try {
            int i = dataUrl.indexOf(',');
            byte[] octets = Base64.decode(i >= 0 ? dataUrl.substring(i + 1) : dataUrl, Base64.DEFAULT);
            final Bitmap bm = BitmapFactory.decodeByteArray(octets, 0, octets.length);
            if (bm == null) {
                fin(id, erreur("image illisible"));
                return id;
            }
            TextRecognizer r = TextRecognition.getClient(TextRecognizerOptions.DEFAULT_OPTIONS);
            r.process(InputImage.fromBitmap(bm, 0))
                    .addOnSuccessListener(new OnSuccessListener<Text>() {
                        @Override
                        public void onSuccess(Text t) {
                            try {
                                fin(id, versJson(t, bm.getWidth(), bm.getHeight()));
                            } catch (Throwable e) {
                                fin(id, erreur("résultat illisible"));
                            }
                        }
                    })
                    .addOnFailureListener(new OnFailureListener() {
                        @Override
                        public void onFailure(Exception e) {
                            fin(id, erreur(e.getMessage()));
                        }
                    });
        } catch (Throwable t) {
            fin(id, erreur(t.getMessage()));
        }
        return id;
    }

    /** null tant que la lecture n'est pas terminée ; ensuite le JSON (consommé une seule fois). */
    public static String resultat(long id) {
        if (id != courant) return erreur("lecture annulée");
        String r = resultat;
        if (r != null) resultat = null;
        return r;
    }
}
