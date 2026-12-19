package android.content;
import java.util.*;
public interface SharedPreferences {
  boolean getBoolean(String k, boolean d); int getInt(String k, int d); long getLong(String k, long d); String getString(String k, String d); Set<String> getStringSet(String k, Set<String> d);
  Editor edit();
  interface Editor { Editor putBoolean(String k, boolean v); Editor putInt(String k, int v); Editor putLong(String k, long v); Editor putString(String k, String v); Editor putStringSet(String k, Set<String> v); void apply(); }
}