package data.hullmods;

import com.fs.starfarer.api.combat.BaseHullMod;
import com.fs.starfarer.api.combat.MutableShipStatsAPI;
import com.fs.starfarer.api.combat.ShipAPI;
import com.fs.starfarer.api.combat.ShipAPI.HullSize;

/** A fixed shield and armor structure for selected League hulls. */
public class PlattImpactBaffles extends BaseHullMod {
    private static final int KINETIC = 25;
    private static final int MISSILE = 15;
    private static final int BEAM = 12;

    public void applyEffectsBeforeShipCreation(HullSize size, MutableShipStatsAPI stats, String id) {
        stats.getKineticShieldDamageTakenMult().modifyMult(id, 1f - KINETIC / 100f);
        stats.getMissileDamageTakenMult().modifyMult(id, 1f - MISSILE / 100f);
        stats.getBeamShieldDamageTakenMult().modifyMult(id, 1f + BEAM / 100f);
    }

    public String getDescriptionParam(int index, HullSize size) {
        if (index == 0) return KINETIC + "%";
        if (index == 1) return MISSILE + "%";
        if (index == 2) return BEAM + "%";
        return null;
    }

    public boolean isApplicableToShip(ShipAPI ship) {
        return ship != null && ship.getHullSpec() != null &&
               ship.getHullSpec().getBuiltInMods().contains("platt_impact_baffles");
    }

    public String getUnapplicableReason(ShipAPI ship) {
        return "Requires a purpose-built League shield frame.";
    }

    public boolean showInRefitScreenModPickerFor(ShipAPI ship) {
        return false;
    }
}
