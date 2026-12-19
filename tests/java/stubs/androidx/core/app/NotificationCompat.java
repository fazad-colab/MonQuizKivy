package androidx.core.app;
public class NotificationCompat {
  public static final int PRIORITY_DEFAULT=0, PRIORITY_HIGH=1, PRIORITY_LOW=-1;
  public static class Style {} public static class BigTextStyle extends Style { public BigTextStyle bigText(CharSequence t){ return this; } }
  public static class Builder { final android.app.Notification n = new android.app.Notification();
    public Builder(android.content.Context c, String canal){ n.canal = canal; }
    public Builder setSmallIcon(int i){ return this; } public Builder setContentTitle(CharSequence t){ n.titre = String.valueOf(t); return this; }
    public Builder setContentText(CharSequence t){ n.texte = String.valueOf(t); return this; } public Builder setStyle(Style s){ return this; }
    public Builder setPriority(int p){ return this; } public Builder setAutoCancel(boolean b){ return this; } public Builder setContentIntent(android.app.PendingIntent p){ return this; }
    public android.app.Notification build(){ return n; } }
}