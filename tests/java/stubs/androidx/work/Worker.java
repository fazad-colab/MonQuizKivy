package androidx.work;
public abstract class Worker { final android.content.Context c; final WorkerParameters p;
  public Worker(android.content.Context c, WorkerParameters p){ this.c=c; this.p=p; }
  public android.content.Context getApplicationContext(){ return c; } public Data getInputData(){ return p.data; }
  public abstract Result doWork();
  public static class Result { public static Result success(){ return new Result(); } } }