import java.util.LinkedList;
import java.lang.String;

public class Display implements Visitor{
    int boulangerie_count = 0;
    int marché_count = 0;
    int tombe_count = 0;
    protected LinkedList<String> list_name = new LinkedList<String>();

    public void visit(Boulangerie boulangerie) {
        boulangerie_count++;
        list_name.add(boulangerie.name);
        for (Element element : boulangerie.getElements()) {
            element.accept(this);
        }
    }
    public void visit(Marché marché) {
        marché_count++;
        list_name.add(marché.name);
        for (Element element : marché.getElements()) {
            element.accept(this);
        }
    }
    public void visit(Tombe tombe) {
        tombe_count++;
        list_name.add(tombe.name);
        for (Element element : tombe.getElements()) {
            element.accept(this);
        }
    }
}
