import java.util.LinkedList;
public class Box implements Component {
    public LinkedList<Component> boxes = new LinkedList<Component>();

    public void add(Component component) {
        boxes.add(component);
    }

    public void remove(Component component) {
        boxes.remove(component);
    }

    @Override
    public int getCount() {
        int count = 0;
        for (Component component : boxes) {
            count += component.getCount();
        }
        return count;
    }

    @Override
    public int getCountSugar() {
        int count = 0;
        for (Component component : boxes) {
            count += component.getCountSugar();
        }
        return count;
    }
    
}
