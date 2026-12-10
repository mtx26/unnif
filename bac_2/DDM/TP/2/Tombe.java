import java.util.LinkedList;

public class Tombe implements Element {
    protected String name;
    protected LinkedList<Element> elements_boulangerie = new LinkedList<Element>();

    public void accept(Visitor visitor) {
        visitor.visit(this);
    }

    public LinkedList<Element> getElements() {
        return elements_boulangerie;
    }
}