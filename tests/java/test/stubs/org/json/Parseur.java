package org.json; import java.util.*;
class Parseur { final String s; int i=0; Parseur(String s){ this.s=s; }
  void esp(){ while(i<s.length()&&Character.isWhitespace(s.charAt(i))) i++; }
  Object lire() throws JSONException { esp(); char c=s.charAt(i);
    if(c=='{'){ i++; JSONObject o=new JSONObject(); esp(); if(s.charAt(i)=='}'){ i++; return o; } while(true){ esp(); String k=(String)lire(); esp(); i++; Object v=lire(); o.m.put(k,v); esp(); if(s.charAt(i)==','){ i++; continue; } i++; return o; } }
    if(c=='['){ i++; JSONArray a=new JSONArray(); esp(); if(s.charAt(i)==']'){ i++; return a; } while(true){ a.l.add(lire()); esp(); if(s.charAt(i)==','){ i++; continue; } i++; return a; } }
    if(c=='"'){ i++; StringBuilder b=new StringBuilder(); while(s.charAt(i)!='"'){ char d=s.charAt(i++); if(d=='\\'){ char e=s.charAt(i++); if(e=='u'){ b.append((char)Integer.parseInt(s.substring(i,i+4),16)); i+=4; } else b.append(e=='n'?'\n':e); } else b.append(d); } i++; return b.toString(); }
    if(s.startsWith("true",i)){ i+=4; return Boolean.TRUE; } if(s.startsWith("false",i)){ i+=5; return Boolean.FALSE; } if(s.startsWith("null",i)){ i+=4; return null; }
    int j=i; while(j<s.length()&&"+-.0123456789eE".indexOf(s.charAt(j))>=0) j++; String n=s.substring(i,j); i=j; return n.contains(".")||n.contains("e")||n.contains("E")?(Object)Double.valueOf(n):(Object)Long.valueOf(n); } }