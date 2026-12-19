package org.json; import java.util.*;
public class JSONArray { final List<Object> l = new ArrayList<>(); public int length(){ return l.size(); }
  public JSONObject getJSONObject(int i) throws JSONException { Object o=l.get(i); if(!(o instanceof JSONObject)) throw new JSONException("objet"); return (JSONObject)o; } }