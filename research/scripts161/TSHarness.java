import java.lang.reflect.Field;
import java.util.*;
import java.io.*;
// Round 161 harness: runs the UNMODIFIED published SelfCitationTextGenerator (constructor = full run incl. its own save),
// then reads its private fields by reflection to recover paragraph-initial flags. Consumes no random numbers.
public class TSHarness {
  public static void main(String[] a) throws Exception {
    Object g = new de.voynich.text.SelfCitationTextGenerator();
    Class<?> c = g.getClass();
    Field fT = c.getDeclaredField("generatedText"); fT.setAccessible(true);
    Field fL = c.getDeclaredField("lineArrays"); fL.setAccessible(true);
    Field fP = c.getDeclaredField("paragraphInitialLineArrays"); fP.setAccessible(true);
    List<?> text = (List<?>) fT.get(g); List<?> lines = (List<?>) fL.get(g); List<?> par = (List<?>) fP.get(g);
    Set<Object> pset = Collections.newSetFromMap(new IdentityHashMap<>()); pset.addAll(par);
    int off = text.size() - lines.size();
    try (PrintWriter w = new PrintWriter(new OutputStreamWriter(new FileOutputStream(a[0]), "UTF-8"))) {
      for (int i = 0; i < text.size(); i++) {
        boolean pi = i < off ? true : pset.contains(lines.get(i - off));
        w.println((pi ? "P" : "-") + "\t" + text.get(i));
      }
    }
  }
}
