// Standalone test process. The game supplies the purchase and blueprint rules.
// Only the campaign state and the API objects carrying the CSV records are mocked.
import com.fs.starfarer.api.*;
import com.fs.starfarer.api.campaign.*;
import com.fs.starfarer.api.campaign.econ.SubmarketAPI;
import com.fs.starfarer.api.campaign.impl.items.ShipBlueprintItemPlugin;
import com.fs.starfarer.api.campaign.rules.MemoryAPI;
import com.fs.starfarer.api.combat.ShipAPI.HullSize;
import com.fs.starfarer.api.combat.ShipHullSpecAPI;
import com.fs.starfarer.api.fleet.FleetMemberAPI;
import com.fs.starfarer.api.impl.campaign.ids.*;
import com.fs.starfarer.api.impl.campaign.submarkets.MilitarySubmarketPlugin;
import java.awt.Color;
import java.io.*;
import java.lang.reflect.Proxy;
import java.util.*;
import java.util.function.BiFunction;

class CampaignAccess {
    static String commission;
    static RepLevel standing;
    static final List<ShipHullSpecAPI> candidates = new ArrayList<>();
    static final Set<String> learned = new HashSet<>();

    static <T> T mock(Class<T> type, BiFunction<String, Object[], Object> handler) {
        return type.cast(Proxy.newProxyInstance(type.getClassLoader(), new Class<?>[]{type},
                (obj, method, args) -> handler.apply(method.getName(), args)));
    }

    static MilitarySubmarketPlugin setup() {
        Global.setSettings(mock(SettingsAPI.class, (key, args) -> switch (key) {
            case "getAllShipHullSpecs" -> new ArrayList<>(candidates);
            case "getHullSpec" -> candidates.get(0);
            case "getCurrentState" -> GameState.CAMPAIGN;
            case "getColor" -> Color.WHITE;
            case "getInt" -> 1;
            case "getFloat" -> 1f;
            case "getBoolean" -> false;
            default -> null;
        }));
        var memory = mock(MemoryAPI.class, (key, args) ->
                key.equals("getString") && MemFlags.FCM_FACTION.equals(args[0]) ? commission : null);
        var player = mock(CharacterDataAPI.class, (key, args) ->
                key.equals("getMemoryWithoutUpdate") ? memory : null);
        var faction = mock(FactionAPI.class, (key, args) -> switch (key) {
            case "getId" -> Factions.PERSEAN;
            case "getCustomBoolean" -> Factions.CUSTOM_OFFERS_COMMISSIONS.equals(args[0]);
            case "getRelationshipLevel" -> standing;
            default -> null;
        });
        var messages = mock(MessageDisplayAPI.class, (key, args) -> null);
        var ui = mock(CampaignUIAPI.class, (key, args) -> key.equals("getMessageDisplay") ? messages : null);
        var playerFaction = mock(FactionAPI.class, (key, args) -> switch (key) {
            case "knowsShip" -> learned.contains(args[0]);
            case "addKnownShip" -> learned.add((String)args[0]);
            default -> null;
        });
        Global.setSoundPlayer(mock(SoundPlayerAPI.class, (key, args) -> null));
        Global.setSector(mock(SectorAPI.class, (key, args) -> switch (key) {
            case "getCharacterData" -> player;
            case "getCampaignUI" -> ui;
            case "getPlayerFaction" -> playerFaction;
            case "isExtMode" -> false;
            case "getFaction" -> faction;
            default -> null;
        }));
        var market = new MilitarySubmarketPlugin();
        market.init(mock(SubmarketAPI.class, (key, args) -> key.equals("getFaction") ? faction : null));
        return market;
    }

    public static void main(String[] args) throws Exception {
        var market = setup();
        var blueprint = new ShipBlueprintItemPlugin();
        int purchases = 0, drops = 0, ships = 0;
        var input = new BufferedReader(new InputStreamReader(System.in));
        for (String line : input.lines().toList()) {
            String[] row = line.split("\t");
            String id = row[0];
            var tags = Set.of(row[3].split(",\\s*"));
            var hull = mock(ShipHullSpecAPI.class, (key, a) -> switch (key) {
                case "getHullId" -> id;
                case "getHullSize" -> HullSize.valueOf(row[1]);
                case "hasTag" -> tags.contains(a[0]);
                case "getRarity" -> Float.parseFloat(row[4]);
                default -> null;
            });
            if (!hull.hasTag(Tags.MILITARY_MARKET_ONLY) || hull.hasTag(Tags.NO_SELL))
                throw new AssertionError(id + " incorrect market tags");
            var member = mock(FleetMemberAPI.class, (key, a) -> switch (key) {
                case "getHullSpec" -> hull;
                case "getFleetPointCost" -> Integer.parseInt(row[2]);
                default -> null;
            });
            for (String employer : new String[]{null, Factions.HEGEMONY, Factions.PERSEAN}) {
                commission = employer;
                for (RepLevel level : RepLevel.values()) {
                    standing = level;
                    boolean expected = Factions.PERSEAN.equals(employer)
                            && level.isAtWorst(RepLevel.valueOf(row[5]));
                    boolean blocked = market.isIllegalOnSubmarket(member, SubmarketPlugin.TransferAction.PLAYER_BUY);
                    if (expected == blocked) throw new AssertionError(id + " " + employer + " " + level);
                    purchases++;
                }
            }
            // A single eligible candidate makes every check deterministic.
            commission = null;
            candidates.clear();
            candidates.add(hull);
            for (String filter : args) {
                String result = blueprint.resolveDropParamsToSpecificItemData(filter, new Random(47));
                if (!id.equals(result)) throw new AssertionError(id + " excluded by " + filter);
                drops++;
            }
            var item = new SpecialItemData(Items.SHIP_BP, id);
            blueprint.init(mock(CargoStackAPI.class, (key, a) -> key.equals("getSpecialDataIfSpecial") ? item : null));
            if (!blueprint.shouldRemoveOnRightClickAction()) throw new AssertionError("Already known " + id);
            blueprint.performRightClickAction();
            if (!learned.contains(id) || blueprint.shouldRemoveOnRightClickAction())
                throw new AssertionError("Failed to learn " + id);
            ships++;
        }
        if (ships == 0 || drops == 0) throw new AssertionError("No input");
        System.out.printf("PASS %d hulls, %d purchase decisions, %d blueprint checks, %d ships learned%n",
                ships, purchases, drops, learned.size());
    }
}
