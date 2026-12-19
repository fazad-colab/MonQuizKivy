package androidx.work; import java.util.concurrent.TimeUnit;
public class OneTimeWorkRequest extends WorkRequest { public static class Builder { final OneTimeWorkRequest r = new OneTimeWorkRequest();
  public Builder(Class<? extends Worker> c){ r.classe = c.getSimpleName(); } public Builder setInitialDelay(long d, TimeUnit u){ r.delai = u.toMillis(d); return this; }
  public Builder setInputData(Data d){ r.data = d; return this; } public OneTimeWorkRequest build(){ return r; } } }