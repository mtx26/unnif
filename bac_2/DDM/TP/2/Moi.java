public class Moi implements Visitor{
    int boulangerie_count = 0;
    int marché_count = 0;
    int tombe_count = 0;

    public void visit(Boulangerie boulangerie) {
        boulangerie_count++;
        for (Element element : boulangerie.getElements()) {
            element.accept(this);
        }
    }
    public void visit(Marché marché) {
        marché_count++;
        for (Element element : marché.getElements()) {
            element.accept(this);
        }
    }
    public void visit(Tombe tombe) {
        tombe_count++;
        for (Element element : tombe.getElements()) {
            element.accept(this);
        }
    }
}
