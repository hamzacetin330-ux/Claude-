import org.umineko.installer.Item;
import org.umineko.installer.LinkScraper;

/** Prints what the installer's page reader finds on the downloads page, as JSON lines. */
public class DumpItems {
    public static void main(String[] args) throws Exception {
        for (Item it : LinkScraper.scrape(args[0])) {
            org.json.JSONObject o = new org.json.JSONObject();
            o.put("label", it.label);
            o.put("md5", it.md5 == null ? org.json.JSONObject.NULL : it.md5);
            o.put("urls", new org.json.JSONArray(it.urls));
            o.put("supported", it.supported);
            o.put("selected", it.selected);
            System.out.println(o);
        }
    }
}
