package org.fazad.scanner;

import android.content.ContentResolver;
import android.content.ContentValues;
import android.content.Context;
import android.content.Intent;
import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.graphics.Matrix;
import android.media.ExifInterface;
import android.net.Uri;
import android.os.Build;
import android.provider.MediaStore;
import android.util.Base64;

import java.io.ByteArrayOutputStream;
import java.io.InputStream;

/**
 * Prise de photo et lecture d'image pour le scanner, SANS permission caméra, SANS FileProvider et SANS modifier le manifest :
 *  - l'appareil photo du téléphone écrit dans une entrée MediaStore créée par l'application ;
 *  - la galerie passe par le sélecteur système (ACTION_GET_CONTENT).
 * L'image est relue, remise à l'endroit (EXIF), réduite, puis renvoyée à la page sous forme de « data URL » JPEG.
 * Cette classe n'utilise que des API Android : elle compile même sans ML Kit.
 */
public class Scanner {
    public static final int REQ_CAMERA = 7301;
    public static final int REQ_GALERIE = 7302;

    private Scanner() {}

    /** Crée l'emplacement où l'appareil photo écrira la photo (null en cas d'échec). */
    public static Uri creerUriPhoto(Context c) {
        try {
            ContentValues v = new ContentValues();
            v.put(MediaStore.Images.Media.DISPLAY_NAME, "arene_scan_" + System.currentTimeMillis() + ".jpg");
            v.put(MediaStore.Images.Media.MIME_TYPE, "image/jpeg");
            if (Build.VERSION.SDK_INT >= 29) v.put(MediaStore.Images.Media.RELATIVE_PATH, "Pictures/ArenedesMaths");
            return c.getContentResolver().insert(MediaStore.Images.Media.EXTERNAL_CONTENT_URI, v);
        } catch (Throwable t) {
            return null;
        }
    }

    public static Intent intentCamera(Uri sortie) {
        Intent i = new Intent(MediaStore.ACTION_IMAGE_CAPTURE);
        i.putExtra(MediaStore.EXTRA_OUTPUT, sortie);
        i.addFlags(Intent.FLAG_GRANT_WRITE_URI_PERMISSION | Intent.FLAG_GRANT_READ_URI_PERMISSION);
        return i;
    }

    public static Intent intentGalerie() {
        Intent i = new Intent(Intent.ACTION_GET_CONTENT);
        i.setType("image/*");
        i.addCategory(Intent.CATEGORY_OPENABLE);
        return Intent.createChooser(i, "Choisir une image");
    }

    /** Facteur de réduction (puissance de 2) pour que le plus grand côté reste inférieur à 2 × max pendant le décodage. */
    static int echelle(int largeur, int hauteur, int max) {
        int plus = Math.max(largeur, hauteur), s = 1;
        while (plus / (s * 2) >= max) s *= 2;
        return s;
    }

    /** Rotation (en degrés) correspondant au code d'orientation EXIF. */
    static int degres(int exif) {
        switch (exif) {
            case ExifInterface.ORIENTATION_ROTATE_90: return 90;
            case ExifInterface.ORIENTATION_ROTATE_180: return 180;
            case ExifInterface.ORIENTATION_ROTATE_270: return 270;
            default: return 0;
        }
    }

    /** Lit l'image, la remet à l'endroit, la réduit à maxCote pixels et renvoie « data:image/jpeg;base64,… » (null si impossible). */
    public static String lire(Context c, Uri uri, int maxCote) {
        if (uri == null) return null;
        try {
            ContentResolver cr = c.getContentResolver();
            BitmapFactory.Options o = new BitmapFactory.Options();
            o.inJustDecodeBounds = true;
            InputStream in = cr.openInputStream(uri);
            if (in == null) return null;
            BitmapFactory.decodeStream(in, null, o);
            in.close();
            if (o.outWidth <= 0 || o.outHeight <= 0) return null;
            BitmapFactory.Options d = new BitmapFactory.Options();
            d.inSampleSize = echelle(o.outWidth, o.outHeight, maxCote);
            in = cr.openInputStream(uri);
            Bitmap bm = BitmapFactory.decodeStream(in, null, d);
            if (in != null) in.close();
            if (bm == null) return null;
            int rot = 0;
            if (Build.VERSION.SDK_INT >= 24) {
                try {
                    InputStream ie = cr.openInputStream(uri);
                    if (ie != null) {
                        rot = degres(new ExifInterface(ie).getAttributeInt(ExifInterface.TAG_ORIENTATION, ExifInterface.ORIENTATION_NORMAL));
                        ie.close();
                    }
                } catch (Throwable t) {
                    rot = 0;
                }
            }
            float k = Math.min(1f, (float) maxCote / Math.max(bm.getWidth(), bm.getHeight()));
            if (rot != 0 || k < 1f) {
                Matrix m = new Matrix();
                if (rot != 0) m.postRotate(rot);
                if (k < 1f) m.postScale(k, k);
                Bitmap r = Bitmap.createBitmap(bm, 0, 0, bm.getWidth(), bm.getHeight(), m, true);
                if (r != bm) bm.recycle();
                bm = r;
            }
            ByteArrayOutputStream out = new ByteArrayOutputStream();
            bm.compress(Bitmap.CompressFormat.JPEG, 88, out);
            bm.recycle();
            return "data:image/jpeg;base64," + Base64.encodeToString(out.toByteArray(), Base64.NO_WRAP);
        } catch (Throwable t) {                 // OutOfMemoryError comprise : l'application ne doit jamais planter ici
            return null;
        }
    }

    /** Supprime la photo temporaire créée par creerUriPhoto (pour ne pas encombrer la galerie de l'élève). */
    public static void supprimer(Context c, Uri uri) {
        try {
            if (uri != null) c.getContentResolver().delete(uri, null, null);
        } catch (Throwable t) {
            // pas grave
        }
    }
}
