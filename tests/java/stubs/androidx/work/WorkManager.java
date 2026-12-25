package androidx.work; import java.util.*;
public class WorkManager { public static final Map<String,WorkRequest> PLANIFIE = new LinkedHashMap<>(); public static final List<String> ANNULE = new ArrayList<>();
  public static WorkManager getInstance(android.content.Context c){ return new WorkManager(); }
  public void enqueueUniqueWork(String n, ExistingWorkPolicy p, OneTimeWorkRequest r){ PLANIFIE.put(n, r); }
  public void enqueueUniquePeriodicWork(String n, ExistingPeriodicWorkPolicy p, PeriodicWorkRequest r){ PLANIFIE.put(n, r); }
  public void cancelUniqueWork(String n){ PLANIFIE.remove(n); ANNULE.add(n); } }