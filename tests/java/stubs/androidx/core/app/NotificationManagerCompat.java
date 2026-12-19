package androidx.core.app;
import java.util.*;
public class NotificationManagerCompat { public static final List<Object[]> POSTEES = new ArrayList<>();
  public static NotificationManagerCompat from(android.content.Context c){ return new NotificationManagerCompat(); }
  public void notify(int id, android.app.Notification n){ POSTEES.add(new Object[]{id, n.canal, n.titre, n.texte}); } }