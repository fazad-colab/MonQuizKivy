package android.content;
import java.util.*;
public class Context {
  public static final int MODE_PRIVATE = 0; public static final String NOTIFICATION_SERVICE = "notification";
  public final Map<String,Object> m = new HashMap<>();
  public SharedPreferences getSharedPreferences(String n, int mode) {
    return new SharedPreferences() {
      public boolean getBoolean(String k, boolean d){ Object o=m.get(k); return o==null?d:(Boolean)o; }
      public int getInt(String k, int d){ Object o=m.get(k); return o==null?d:(Integer)o; }
      public long getLong(String k, long d){ Object o=m.get(k); return o==null?d:(Long)o; }
      public String getString(String k, String d){ Object o=m.get(k); return o==null?d:(String)o; }
      @SuppressWarnings("unchecked") public Set<String> getStringSet(String k, Set<String> d){ Object o=m.get(k); return o==null?d:(Set<String>)o; }
      public Editor edit(){ return new Editor(){
        public Editor putBoolean(String k, boolean v){ m.put(k,v); return this; } public Editor putInt(String k, int v){ m.put(k,v); return this; }
        public Editor putLong(String k, long v){ m.put(k,v); return this; } public Editor putString(String k, String v){ m.put(k,v); return this; }
        public Editor putStringSet(String k, Set<String> v){ m.put(k,new HashSet<>(v)); return this; } public void apply(){} }; }
    }; }
  public Context getApplicationContext(){ return this; }
  public Object getSystemService(String n){ return null; }
  public android.content.pm.PackageManager getPackageManager(){ return new android.content.pm.PackageManager(); }
  public String getPackageName(){ return "org.test"; }
  public android.content.pm.ApplicationInfo getApplicationInfo(){ return new android.content.pm.ApplicationInfo(); }
}