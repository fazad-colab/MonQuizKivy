package org.fazad.rappels;

import android.content.Context;

import androidx.annotation.NonNull;
import androidx.work.WorkerParameters;

/** Ancien nom de la surveillance (toutes les 6 h) : gardé pour qu'une tâche déjà planifiée avant la mise à jour ne soit pas perdue. Remplacée par VeilleWorker. */
public class VerifWorker extends VeilleWorker {
    public VerifWorker(@NonNull Context contexte, @NonNull WorkerParameters parametres) {
        super(contexte, parametres);
    }
}
