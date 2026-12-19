package org.json; import java.util.*;
public class JSONObject { final Map<String,Object> m = new LinkedHashMap<>();
  public JSONObject(){} public JSONObject(String s) throws JSONException { Object o = new Parseur(s).lire(); if(!(o instanceof JSONObject)) throw new JSONException("objet attendu"); m.putAll(((JSONObject)o).m); }
  public int optInt(String k){ return optInt(k,0); } public int optInt(String k,int d){ Object o=m.get(k); return o instanceof Number?((Number)o).intValue():d; }
  public long optLong(String k,long d){ Object o=m.get(k); return o instanceof Number?((Number)o).longValue():d; }
  public double optDouble(String k,double d){ Object o=m.get(k); return o instanceof Number?((Number)o).doubleValue():d; }
  public String optString(String k){ return optString(k,""); } public String optString(String k,String d){ Object o=m.get(k); return o instanceof String?(String)o:(o==null?d:String.valueOf(o)); }
  public JSONArray optJSONArray(String k){ Object o=m.get(k); return o instanceof JSONArray?(JSONArray)o:null; } public JSONObject optJSONObject(String k){ Object o=m.get(k); return o instanceof JSONObject?(JSONObject)o:null; }
  public JSONArray getJSONArray(String k) throws JSONException { JSONArray a=optJSONArray(k); if(a==null) throw new JSONException(k); return a; } }