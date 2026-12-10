import java.util.LinkedList;
import java.lang.String;

public class Marché implements Element {
    protected String name; 
    protected LinkedList<Element> elements_boulangerie = new LinkedList<Element>();

    public void accept(Visitor visitor) {
        visitor.visit(this);
    }

    public LinkedList<Element> getElements() {
        return elements_boulangerie;
    }
}