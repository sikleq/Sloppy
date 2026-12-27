from patch.api import *

_NC_CDN = "../icons/units/npc_dota_neutral_"


def build():
    write_head("7.38", "19.02.2025")

    # ===== GENERAL UPDATES =====
    W(section("General Updates"))

    W(plain_header("Major Mechanics"))
    W(ul_open())
    W(li("Skill points can now be spent on All Attributes starting at level 2 instead of level 6", t("REWORK")))
    W(li("Universal Heroes' damage per attribute decreased from 0.7 to 0.45", b(0.7, 0.45), extra=inline_note("As a result, many heroes have had their Base Damages and attribute gains changed")))
    W(li("Reflected spells now benefit from all bonuses the original cast had, including the following", t("NEW"), extra=inline_note("Caster's facet upgrades<br>Bonuses from talents<br>Aghanim's Shard and Aghanim's Scepter upgrades — Upgrades used to depend on Aghanim's items the reflecting unit had")))
    W(li("Slow Resistance now also increases minimum movement speed by the slow resist percentage", t("NEW"), extra=inline_note("20% Slow Resistance increases your minimum movement speed from 100 to 120")))
    W(li("Units no longer gain bonus movement speed during the night", t("DEL")))
    W(li("Items that have entered a Hero's backpack for the very first time now have a 3 second grace period where they can be swapped into the main inventory without any cooldown. This can only happen once per item per Hero", t("NEW")))
    W(ul_close())
    # Glyph and Scan are abilities every team has: a category of their own, an ability's header (owner 2026-11-04)
    W(plain_header("Team Abilities"))
    W(ability("Glyph of Fortification", icon_url="../icons/abilities/hud_glyph.png", innate=False))
    W(ul_open())
    W(li("Creep duration decreased from 4s to 3s", b(4, 3)))
    W(ul_close())

    W(plain_header("Wandering Waters", new="New mechanic", terrain_link="7.38"))
    W(ul_open())
    W(mech_story([
        "The top and bottom outer rim areas are now flooded by streams of traversable water. These streams have a "
        "current, starting near the T3 towers (right before the medium camp location), down to the T1 towers (former "
        "Twin Gate location). Radiant and Dire main jungles now also have a stream with moderate current, starting near "
        "the small camp close to the mid T1 towers. They join the outer streams, crossing the safelane near the T2 towers.",
        "Going downstream increases current and max movement speed, while going upstream inflicts no penalty: "
        "the bonus depends on the faced direction, from <b>100%</b> while going downstream to <b>0%</b> at 90 degrees."],
        table=mech_table(["Current", "Where", "Max bonus speed"], [
            ["Strong", "From stream beginnings near each base up to the waterfalls near T2 towers", "<b>150</b>"],
            ["Moderate", "All other stream sections", "<b>100</b>"]]),
        maps=["These streams have a current"],
        buttons=[("top and bottom outer rim areas", "The top and bottom outer rim areas are now flooded by streams of traversable water"),
                 ("main jungles", "Radiant and Dire main jungles now also have a stream with moderate current")]))
    W(li("The top and bottom outer rim areas are now flooded by streams of traversable water", t("NEW"), covered=True))
    W(li("These streams have a current, starting near the T3 towers (right before the medium camp location), down to the T1 towers (former Twin Gate location)", t("NEW"), covered=True))
    W(li("Going downstream increases current and max movement speed, while going upstream inflicts no penalty", t("NEW"), covered=True, extra=inline_note("Streams are separated by two zones: ones with a 'strong current' which provides up to 150 bonus movement speed and ones with a 'moderate current' which provides up to 100 bonus speed. The current is 'strong' from stream beginnings near each base up to the waterfalls near T2 towers. All other stream sections are considered to have a 'moderate current'<br>Bonus value depends on the faced direction, ranging from 100% while going downstream to 0% at 90 degrees")))
    W(li("Radiant and Dire main jungles now also have a stream with moderate current, starting near the small camp close to the mid T1 towers. They join the outer streams, crossing the safelane near the T2 towers", t("NEW"), covered=True))
    W(li("Watchers, camps and pathways in the areas have been slightly adjusted to give way for the stream", t("REWORK")))
    W(ul_close())

    W(plain_header("Map Objectives"))
    # a rune reads as an ability: its icon, its name, its rows (owner 2026-11-04; generator _postprocess_rune_rows)
    W(subgroup("Runes"))
    W(ability("Bounty Rune", icon_url="../icons/runes/bounty.png", innate=False))
    W(ul_open())
    W(li_formula("Gold provided after the initial set rescaled", "36 + (9 per 5 minutes)", "40 + (6 per 4 minutes)",
                 lambda M: 36 + 9 * (M // 5), lambda M: 40 + 6 * (M // 4),
                 levels=[4, 5, 8, 10, 12, 15, 16, 20, 25, 30, 35, 40, 45, 50, 55, 60],
                 level_fmt=lambda M: f"{M}:00", headline_level=4, jump_at=None, value_fmt="{:g}g"))
    W(li("Spawn interval increased from 3 minutes to 4 minutes", b(3, 4, l=True)))
    W(ul_close())
    W(ability("Wisdom Rune", icon_url="../icons/runes/wisdom.png", innate=False))
    W(ul_open())
    W(li("Wisdom Runes removed and replaced with new buildings: Shrines of Wisdom", t("DEL")))
    W(ul_close())
    W(subgroup("Lotus Pools"))
    W(ul_open())
    # built as Wandering Waters (owner 2026-11-04): paragraphs, the map in sight, the values in a table under them
    W(mech_story([
        "Lotus Pools will now spawn Great Lotuses after <b>Tier 4</b> Neutral Items are available, and Greater Lotuses after "
        "<b>Tier 5</b> Neutral Items are available. All remaining lotuses in Lotus Pools will be combined and rounded up to "
        "the nearest number of lotuses of the next tier they could form.",
        "Changed the way Healing Lotuses are collected from Lotus Pools: they now have three entrances and an empty region "
        "in the center. Heroes automatically gather lotuses when within range as long as they have available space in their "
        "inventory, and each subsequent lotus in a row takes <b>30%</b> less time. The timer only counts down when all heroes "
        "within range are on the same team, pausing if an enemy hero enters the area and resuming when enemies leave. If "
        "multiple allied heroes are all within range, the Lotus is granted to a random hero."],
        tags=("new", "rework"),
        table=mech_table(
            ["Range from the center", "First lotus", "Second lotus", "Third lotus", "Minimum"],
            [["<b>350</b>", "<b>1.5s</b>", "<b>1.05s</b>", "<b>0.735s</b>", "<b>0.3s</b>"]], labels=False),
        maps=["Changed the way Healing Lotuses"]))
    W(li("Lotus Pools will now spawn Great Lotuses after Tier 4 Neutral Items are available, and Greater Lotuses after Tier 5 Neutral Items are available", t("NEW"), covered=True, extra=inline_note("All remaining lotuses in Lotus Pools will be combined and rounded up to the nearest number of lotuses of the next tier they could form")))
    W(li("Changed the way Healing Lotuses are collected from Lotus Pools: they now have three entrances and an empty region in the center. Heroes automatically gather lotuses when within range as long as they have available space in their inventory, and each subsequent lotus in a row takes 30% less time. The timer only counts down when all heroes within range are on the same team, pausing if an enemy hero enters the area and resuming when enemies leave. If multiple allied heroes are all within range, the Lotus is granted to a random hero", t("REWORK"), covered=True))
    W(ul_close())
    W(subgroup("Shrines of Wisdom", new="New objective"))
    W(ul_open())
    W(mech_story(
        "Shrines of Wisdom are located in the offlane side jungles between the Tier 1 and 2 towers, where the Ancient "
        "camps used to be. They activate every <b>7 minutes</b>, glowing and filling with experience. To gather it a hero "
        "must stand within <b>300 units</b> for <b>3s</b>. Like Lotus Pools, the Shrine will not count down time while an "
        "enemy hero stands within the radius, and will resume only if the enemy hero leaves the area or is killed. "
        "Experience is granted to a random hero within <b>300 units</b> and also to their teammate with the lowest "
        "experience. The values and behavior are identical to Wisdom Runes.",
        maps=["Shrines of Wisdom are located in the offlane side jungles"]))
    W(li("Shrines of Wisdom are located in the offlane side jungles between the Tier 1 and 2 towers where the Ancient camps used to be", t("NEW"), covered=True))
    W(li("The Shrines will activate every 7 minutes, glowing and filling with experience", t("NEW"), covered=True))
    W(li("To gather the experience from an activated Shrine, a hero must stand within 300 units for 3s", t("NEW"), covered=True))
    W(li("Like Lotus Pools, the Shrine will not count down time if an enemy hero contests by standing within the effect radius, and will resume only if the enemy hero leaves the area or is killed", t("NEW"), covered=True))
    W(li("Experience will be granted to a random hero within 300 units of the Shrine and also to their teammate with the lowest experience", t("NEW"), covered=True, extra=inline_note("The values and behavior are identical to Wisdom Runes")))
    W(ul_close())

    W(unit_header("Roshan", "../icons/units/npc_dota_roshan.png", general=False, track=True))
    W(ul_open())
    # Valve's six lines behind a "?" (owner 2026-10-28: "много текста спрятано в [?]") as one paragraph of when Roshan
    # is where (owner 2026-10-30: "не таблицей, а абзацем с удобной информацией")
    # as Wandering Waters (owner 2026-11-04)
    W(mech_story([
        "Roshan is back in the river, with one pit located near each sidelane. He starts in the <b>Bottom pit</b>, slightly "
        "closer to Radiant's jungle entrance. From <b>15:00</b> he follows the time of day: <b>Bottom pit at day</b>, "
        "<b>Top pit at night</b> (slightly closer to Dire's jungle entrance), walking across the river between them.",
        "On the way he no longer gets bonus movement speed, but gets <b>+25%</b> Slow Resistance on top of his base "
        "one. Only the active pit shows as a minimap icon."],
        tags=("rework",), maps=["Roshan is back in the river"]))
    W(li("Roshan is back in the river, with one pit located near each sidelane", t("REWORK"), covered=True))
    # Valve's "basic 25% Slow Resistance" out of the paragraph, a row of its own (owner 2026-11-06)
    W(li("Now has +25% base Slow Resistance", t("NEW")))
    W(li("Added a Roshan icon near the minimap that shows Roshan's state (alive, dead, maybe alive) and location", t("QoL"), extra=inline_note("If Roshan is dead, the status will also include a timer until his possible respawn<br>Since Roshan's respawn takes between 8 to 11 minutes, during this window the status will say that he may be alive, but also include a timer until the guaranteed respawn<br>If a team gains vision over Roshan or Roshan's Roar of Retribution is heard during this status, the timer will be updated to inform that Roshan is alive<br>Templar Assassin's Third Eye Innate will cause the icon to display exactly when and where Roshan will respawn")))
    W(li("Knockback now has a 2s cooldown before it can be applied to the same unit again", t("NERF"), extra=inline_note("The knockback of Roshan's Walk: since 7.33 Roshan pushes units aside while walking between his pits (listed among knockback effects in 7.36b)")))
    W(li("Roshan no longer drops " + item_link("Aghanim's Blessing"), t("DEL")))
    W(ul_close())
    W(ability_change(None, {"name": "Throw", "icon_url": "../icons/abilities/roshan_grab_and_throw.png",
                            "desc": ["When running into a hero while moving between pits, Roshan will stop and grab them before violently throwing them away. Upon landing, heroes are stunned for 1s and take 200 pure damage + 0.5% of target's current health per minute of game time. Each time Roshan throws a hero, he gains 70 bonus movement speed and increases throw damage by additional 100 until he reaches his destination pit. After 5 throws Roshan ignores heroes on his way",
                                     # every value as a pair: a table beside the card (owner 2026-11-07, variant A)
                                     "Stun: 1s. Pure damage: 200. Current health damage: 0.5% per minute. Bonus movespeed per throw: 70. Max bonus movespeed: 300. Damage per throw: 100. Throws before ignoring heroes: 5. Throw distance: 1500. Can be blocked by spell-blocking abilities and items, like " + mech_example("Linken's Sphere") + ", but can't be reflected. Heroes will be thrown away from Roshan based on their relative position to him"]},
                     summary="New ability", tag="new"))
    W(ability("Roar of Retribution", icon_url="../icons/abilities/roshan_revengeroar.png"))
    W(ul_open())
    W(li("Now also applies a 2s Disarm on all affected units", t("NEW")))
    W(li("Radius decreased from 900 to 600", b(900, 600)))
    W(li("Cast point increased from 0.1s to 0.5s", b(0.1, 0.5, l=True)))
    W(li("Cooldown increased from 20s to 60s", b(20, 60, l=True)))
    W(li("Added a unique attack animation for Bash, as well as new animation and particles for Roar of Retribution", t("QoL")))
    W(ul_close())
    W(unit_header("Tormentor", "../icons/units/npc_dota_miniboss.png", general=False, track=True, new_mech="Reworked objective"))
    W(ul_open())
    W(mech_story(
        "There is only a single Tormentor active at a time, repositioned to the corners of the map. It first spawns at "
        "<b>15:00</b> (<b>7:30</b> in Turbo) and depends on the day and night cycle: <b>Radiant side at night, Dire side "
        "at day</b>. As a result, it always appears at the Radiant side first (at the Dire side in Turbo), and Roshan and "
        "Tormentor are always on opposite sides, exceptions may apply in Turbo. Abilities now scale with game time instead "
        "of the number of deaths.",
        tags=("rework",), maps=["Tormentor spawns repositioned to the corners of the map"]))
    W(li("There is only a single Tormentor active at a time", t("REWORK"), covered=True))
    W(li("Tormentor is also dependent on the day and night cycle, so it's at Radiant side at night and at Dire's side at day. As a result, it will always appear at the Radiant side first", t("REWORK"), covered=True, extra=inline_note("Or at Dire side in Turbo<br>Due to this Roshan and Tormentor are always on opposite sides — Exceptions may apply in Turbo")))
    W(li("Tormentor spawns repositioned to the corners of the map", t("REWORK"), covered=True))
    W(li("Tormentor now spawns for the first time at 15:00", t("REWORK"), covered=True, extra=inline_note("7:30 in Turbo")))
    W(li("Abilities now scale with game time instead of the number of deaths", t("REWORK"), covered=True))
    W(li("Tormentor now grants 250 gold to each team member on death", t("NEW"), extra=inline_note("Still grants additional 280 gold when all team members already have Aghanim's Shard")))
    W(ul_close())
    # the formula's variable changed (deaths -> game time): "Scaling reworked" cards, as the generator writes them
    # (patch/scaling_card.py, owner 2026-11-06); descriptions: the game's own of 7.37e and 7.38
    W(scaling_rework("Unyielding Shield", "../icons/abilities/miniboss_unyielding_shield.png", "Passively grants a regenerating All Damage Barrier. Armor can not go below 0.", "Passively grants a regenerating All Damage Barrier. Armor can not go below 0.", [
        ("Damage absorb", "2500 + (200 per death)", "1900 + (20 per minute of game time)"),
        ("Barrier regeneration", "100 + (100 per death)", "30 + (5 per minute of game time)")]))
    W(scaling_rework("Reflect", "../icons/abilities/miniboss_reflect.png", "Reflects damage received evenly to the attacker and all other heroes within 1200 radius", "Reflects damage received evenly to the attacker and all other heroes within 1200 radius", [
        ("Damage percentage", "90 + (20 per death)", "50 + (2 per minute of game time)")]))
    W(ability("The Shining", icon_url="../icons/abilities/miniboss_radiance.png"))
    W(ul_open())
    W(li("Damage per second increased from 30 to 60", b(30, 60)))
    W(li("Radius decreased from 1200 to 1000", b(1200, 1000)))
    W(ul_close())
    W(ability_change(None, {"name": "Alleviation", "icon_url": "../icons/abilities/miniboss_alleviation.png",
                            "desc": ["After death, the Tormentor leaves behind a verdant dale, increasing the regeneration of everyone nearby by <b>2%</b> of their Max Health.",
                                     "Radius: 900. Duration: 15s."]},
                     summary="New ability", tag="new"))

    W(plain_header("Other Terrain Changes", terrain_link="7.38"))
    W(ul_open())
    W(li("The region specific map buffs (Mighty Mines, etc.) have been removed", t("DEL")))
    W(li("Corner outposts have been removed", t("DEL")))
    W(li("The Twin Gates have been repositioned to the corners of the map on a new high ground area near Tormentors", t("REWORK")))
    W(li("Touched up the map in general. Slightly adjusted neutral camps, trees, and cliffs", t("MISC")))
    W(ul_close())

    W(plain_header("Lifesteal", new="Reworked mechanic"))
    W(ul_open())
    # a column per damage type, "Against non-heroes" a block of its own beside it (owner 2026-10-28)
    W(li("Individual abilities no longer have special rules about how lifesteal works in different situations (heroes vs creeps vs illusions, damage types, etc.). Lifesteal mechanics are now consistent across every ability", t("REWORK"), extra=mech_pair(
        mech_table(["Type", "Physical damage", "Magical damage", "Pure damage"],
                   [["Lifesteal", "From attacks", "–", "–"],
                    ["Spell Lifesteal", "From spells", "From spells and attacks", "–"]]),
        mech_table(["Against non-heroes"], [["Reduced by 40%"], ["Reduced by 80%"]]))))
    W(li("The following sources and targets do not provide any lifesteal", t("REWORK"), extra=inline_list("Attacks that do not proc Attack Modifiers <span class=\"pop-note\">(Examples: Cleave, Luna's Bouncing Glaives)</span><br>Attack damage against wards, buildings, or couriers<br>Spell damage against illusions, wards, buildings, or couriers<br>Reflected damage <span class=\"pop-note\">(Example: Blade Mail return damage)</span><br>Spells that remove Health instead of dealing direct damage <span class=\"pop-note\">(Effects that don't break Blink Dagger, like Orb of Venom or Necrophos' Heartstopper Aura)</span><br>Any damage dealt to self or allies")))
    # as the table above (owner 2026-11-06: "этот блок можно таблицей оформить по аналогии с блоком выше"): each
    # ability's icon and what it heals, patch/mech_abilities.py ability_led_rows
    W(li("A small number of abilities that do not use Lifesteal or Spell Lifesteal still result in healing and can benefit from Lifesteal Amp", t("REWORK"), extra=inline_list("Lifestealer's Open Wounds heals attackers for a percentage of the damage done<br>Lifestealer's Feast heals for a percentage of the target's max health<br>Meepo's Ransack heals all Meepos a flat amount for each strike<br><span class=\"pop-note\">Holding Alt while looking at tooltips for these abilities will describe their interaction with Lifesteal Amp</span>")))
    # Valve's QoL row "Holding Alt while looking at items that provide Lifesteal … will show the lifesteal
    # percentages" left out: the block above already says it (owner 2026-10-28)
    W(ul_close())

    # ===== NEUTRAL CREEP UPDATES =====
    W(section("Neutral Creep Updates"))

    # Flooded Camps (label — no own changes; sub-units follow)
    W(plain_header("Flooded Camps", dynamics=False, new="New mechanic"))
    W(ul_open())
    _flooded_camps = camp_table([
        ("Small camp", [(3, "Pollywog", _NC_CDN + "tadpole.png")], 54, 90),
        ("Medium camp", [(2, "Boglet", _NC_CDN + "froglet.png"), (1, "Marshmage Apprentice", _NC_CDN + "froglet_mage.png")], 81, 126),
        ("Large camp", [(2, "Croaker", _NC_CDN + "grown_frog.png"), (1, "Marshmage", _NC_CDN + "grown_frog_mage.png")], 117, 165),
        ("Ancient camp", [(2, "Ancient Croaker", _NC_CDN + "ancient_frog.png"), (1, "Ancient Marshmage", _NC_CDN + "ancient_frog_mage.png")], 163.5, 312),
    ])
    # Valve's sentence on upgrades; only "Easy" -> "Small" (the camp rename, content-rules)
    W(mech_story(
        "Neutral Creep Camps that reside within a stream are considered Flooded Camps, populated with new amphibian "
        "neutral creeps: the Small camp on the rim between tier 1 and tier 2 towers, the Medium camp on the rim near tier 2 "
        "tower, and the Medium camp in the main jungle that was on the stream's way and used to be a Large camp. As the "
        "tides of battle rise, every <b>5 minutes</b> one creep in a Flooded Camp is permanently upgraded to the next tier. "
        "Each camp has 3 units, so at <b>15:00</b> the Small camp becomes a Medium camp and both Medium camps become Large; "
        "at <b>30:00</b> the Medium camp becomes Large and both Large camps become Ancient. Each creep can only be upgraded "
        "twice, meaning a Small camp will never reach an Ancient status (sorry, Pollywogs). Units are not upgraded if the "
        "camp is blocked. Amount of upgraded units can't be increased, so if there is only 1 Ancient creep, attempting to "
        "stack that camp will not create another Ancient creep.",
        table=_flooded_camps))
    W(li("Neutral Creep Camps that reside within a stream are considered Flooded Camps, populated with new amphibian neutral creeps", t("NEW"), covered=True, extra=inline_note("Small camp on the rim between tier 1 and tier 2 towers<br>Medium camp on the rim near tier 2 tower<br>Medium camp in the main jungle that was on the stream's way and used to be a Large camp")))
    W(li("As the tides of battle rise, every 5 minutes one creep in a Flooded Camp is permanently upgraded to the next tier", t("NEW"), covered=True, extra=inline_note("Each camp has 3 units, so at 15:00 the Small camp becomes a Medium camp and both Medium camps become Large; at 30:00 the Medium camp becomes Large and both Large camps become Ancient")))
    W(li("These camps consist of the following creeps" + _flooded_camps, t("NEW"), covered=True))
    W(li("Each creep can only be upgraded twice, meaning a Small camp will never reach an Ancient status (sorry, Pollywogs)", t("NEW"), covered=True))
    W(li("Units are not upgraded if the camp is blocked. Amount of upgraded units can't be increased, so if there is only 1 Ancient creep, attempting to stack that camp will not create another Ancient creep", t("NEW"), covered=True))
    W(ul_close())

    # Pollywog
    W(unit_header("Pollywog", _NC_CDN + "tadpole.png", new="New Level 2 Melee Creep"))
    W(ul_open())
    W(unit_sheet("tadpole"))
    W(ul_close())
    W(ability("Riverborn Aura", icon_url="../icons/abilities/frogmen_riverborn_aura.png"))
    W(ul_open())
    W(li("Passive: All allies within a 1200 range receive a 10/12/14/16% movement speed and outgoing damage bonus, as long as the aura owner is in water"))
    W(ul_close())

    # Boglet
    W(unit_header("Boglet", _NC_CDN + "froglet.png", new="New Level 4 Melee Creep"))
    W(ul_open())
    W(unit_sheet("froglet"))
    W(ul_close())
    W(ability("Arm of the Deep", icon_url="../icons/abilities/frogmen_arm_of_the_deep.png"))
    W(ul_open())
    W(li("Active: Sends out tentacles in the target direction, stunning enemies for 0.8s and dealing 80/100/120/140 damage. Range: 275. Mana Cost: 40. Cooldown: 16s", extra=inline_note("Neutrals will cast this ability on the closest enemy if there are three or more enemies within 550 (2x the ability's cast range) radius. After that all copies of this ability on other neutral Boglets within 1200 range are put on 5s cooldown")))
    W(ul_close())
    W(ability("Riverborn Aura", icon_url="../icons/abilities/frogmen_riverborn_aura.png"))
    W(ul_open())
    W(li("Passive: All allies within a 1200 range receive a 10/12/14/16% movement speed and outgoing damage bonus, as long as the aura owner is in water"))
    W(ul_close())

    # Marshmage Apprentice
    W(unit_header("Marshmage Apprentice", _NC_CDN + "froglet_mage.png", new="New Level 4 Ranged Creep"))
    W(ul_open())
    W(unit_sheet("froglet_mage"))
    W(ul_close())
    W(ability("Water Bubble (Small)", icon_url="../icons/abilities/frogmen_water_bubble_small.png"))
    W(ul_open())
    W(li("Active: Creates a barrier bubble that protects the target from 100/120/140/160 magical damage for 10s. Cast Range: 550, Mana Cost: 90, Cooldown: 16s", extra=inline_note("Neutrals will cast this ability on a random ally that is below 50% health")))
    W(ul_close())
    W(ability("Riverborn Aura", icon_url="../icons/abilities/frogmen_riverborn_aura.png"))
    W(ul_open())
    W(li("Passive: All allies within a 1200 range receive a 10/12/14/16% movement speed and outgoing damage bonus, as long as the aura owner is in water"))
    W(ul_close())

    # Croaker
    W(unit_header("Croaker", _NC_CDN + "grown_frog.png", new="New Level 4 Melee Creep"))
    W(ul_open())
    W(unit_sheet("grown_frog"))
    W(ul_close())
    W(ability("Tendrils of the Deep", icon_url="../icons/abilities/frogmen_tendrils_of_the_deep.png"))
    W(ul_open())
    W(li("Active: Sends out tentacles in a cone shape the target direction, stunning enemies for 1.2s and dealing 120/140/160/180 damage. Range: 300. Mana Cost: 50. Cooldown: 18s", extra=inline_note("Neutrals will cast this ability on the closest enemy if there are three or more enemies within 600 (2x the ability's cast range) radius. After that all copies of this ability on other neutral Croakers within 1200 range are put on 5s cooldown")))
    W(ul_close())
    W(ability("Riverborn Aura", icon_url="../icons/abilities/frogmen_riverborn_aura.png"))
    W(ul_open())
    W(li("Passive: All allies within a 1200 range receive a 10/12/14/16% movement speed and outgoing damage bonus, as long as the aura owner is in water"))
    W(ul_close())

    # Marshmage
    W(unit_header("Marshmage", _NC_CDN + "grown_frog_mage.png", new="New Level 4 Ranged Creep"))
    W(ul_open())
    W(unit_sheet("grown_frog_mage"))
    W(ul_close())
    W(ability("Water Bubble (Medium)", icon_url="../icons/abilities/frogmen_water_bubble_medium.png"))
    W(ul_open())
    W(li("Active: Creates a barrier bubble that protects the target from 150/180/210/240 magical damage for 10s. After the bubble bursts, heals the target for 50% of that amount. Cast Range: 550, Mana Cost: 100, Cooldown: 16s", extra=inline_note("Neutrals will cast this ability on a random ally that is below 50% health")))
    W(ul_close())
    W(ability("Riverborn Aura", icon_url="../icons/abilities/frogmen_riverborn_aura.png"))
    W(ul_open())
    W(li("Passive: All allies within a 1200 range receive a 10/12/14/16% movement speed and outgoing damage bonus, as long as the aura owner is in water"))
    W(ul_close())

    # Ancient Croaker
    W(unit_header("Ancient Croaker", _NC_CDN + "ancient_frog.png", new="New Level 5 Ancient Melee Creep"))
    W(ul_open())
    W(unit_sheet("ancient_frog"))
    W(ul_close())
    W(ability("Congregations of the Deep", icon_url="../icons/abilities/frogmen_congregation_of_the_deep.png"))
    W(ul_open())
    W(li("Active: Sends out tentacles in 6 directions around itself, stunning enemies for 1.4s and dealing 250/275/300/325 damage. Range: 300. Mana Cost: 70. Cooldown: 20s", extra=inline_note("Neutrals will cast this ability if there are three or more enemies within 600 (2x the ability's range) radius and at least one unit is within cast range. After that all copies of this ability on other neutral Ancient Croakers within 1200 range are put on 5s cooldown")))
    W(ul_close())
    W(ability("Riverborn Aura", icon_url="../icons/abilities/frogmen_riverborn_aura.png"))
    W(ul_open())
    W(li("Passive: All allies within a 1200 range receive a 10/12/14/16% movement speed and outgoing damage bonus, as long as the aura owner is in water"))
    W(ul_close())

    # Ancient Marshmage
    W(unit_header("Ancient Marshmage", _NC_CDN + "ancient_frog_mage.png", new="New Level 5 Ancient Ranged Creep"))
    W(ul_open())
    W(unit_sheet("ancient_frog_mage"))
    W(ul_close())
    W(ability("Water Bubble (Large)", icon_url="../icons/abilities/frogmen_water_bubble_large.png"))
    W(ul_open())
    W(li("Active: Creates a barrier bubble that protects the target from 210/240/270/300 magic damage for 10s. After the bubble bursts, heals the target and all allies in a 675 radius for 50% of that amount. Cast Range: 550, Mana Cost: 110, Cooldown: 16s", extra=inline_note("Neutrals will cast this ability on a random ally that is below 50% health")))
    W(ul_close())
    W(ability("Riverborn Aura", icon_url="../icons/abilities/frogmen_riverborn_aura.png"))
    W(ul_open())
    W(li("Passive: All allies within a 1200 range receive a 10/12/14/16% movement speed and outgoing damage bonus, as long as the aura owner is in water"))
    W(ul_close())

    # Ancient Prowlers (label — no own changes; sub-units follow)
    W(plain_header("Ancient Prowlers", dynamics=False, new="Returning camp"))
    W(ul_open())
    # built as Flooded Camps (owner 2026-11-04): Valve's "?" in the text, the camp's numbers in its table
    W(mech_story(
        "Prowlers have returned as an Ancient Neutral Camp. The Neutral creeps upgrade system was introduced since "
        "Prowlers removal, so their bounty and stats will increase over time.",
        table=camp_table([
            ("Ancient camp", [(2, "Ancient Prowler Acolyte", _NC_CDN + "prowler_acolyte.png"),
                              (1, "Ancient Prowler Shaman", _NC_CDN + "prowler_shaman.png")],
             (158, 179.5, b(179.5, 158)), (314, 195, b(195, 314)))])))
    W(li("Prowlers have returned as an Ancient Neutral Camp: "
         + creep_ref("Ancient Prowler Acolyte", _NC_CDN + "prowler_acolyte.png", 2) + ", "
         + creep_ref("Ancient Prowler Shaman", _NC_CDN + "prowler_shaman.png", 1),
         t("NEW"), covered=True, extra=inline_note("Average bounty: 158 gold and 314 XP — Previously average bounty was 179.5 gold and 195 XP. However, the Neutral creeps upgrade system was introduced since Prowlers removal, so their bounty and stats will increase over time")))
    W(ul_close())

    # Ancient Prowler Acolyte
    W(unit_header("Ancient Prowler Acolyte", _NC_CDN + "prowler_acolyte.png", label="Returning Ancient Melee Creep", general=False))
    W(ul_open())
    W(unit_sheet("prowler_acolyte", changes={
        "Health": (600, b(600, 750)), "XP": (50, b(50, 95)), "BAT": ("1.5s", b(1.5, 2, l=True)),
        "Attack Speed": (100, b(100, 135)), "Attack Point": ("0.83s", b(0.83, 0.3, l=True)),
        "Turn Rate": (0.5, b(0.5, 0.9)), "Gold": ("52-58", br(52, 58, 37, 43))},
        notes={"Attack Point": "These changes result in longer attack time, but smaller time between attacks, leaving overall DPS unchanged"}))
    W(li("Health increased from 600 to 750", b(600, 750), covered=True))
    W(li("XP Bounty increased from 50 to 95", b(50, 95), covered=True))
    W(li("Base Attack Time increased from 1.5s to 2s", b(1.5, 2, l=True), covered=True))
    W(li("Base Attack Speed increased from 100 to 135", b(100, 135), covered=True))
    W(li("Attack Point decreased from 0.83s to 0.3s", b(0.83, 0.3, l=True), covered=True))
    W(li("Turn Rate improved from 0.5 to 0.9", b(0.5, 0.9), covered=True))
    W(li("Gold Bounty decreased from 52-58 to 37-43", br(52, 58, 37, 43), covered=True))
    W(ul_close())
    W(ability("Prowler Aura", icon_url="../icons/abilities/spawnlord_aura.png"))
    W(ul_open())
    W(li("Lifesteal rescaled from 10% to 9/10/11/12%", b(10, [9, 10, 11, 12])))
    W(li("Health Regen rescaled from 10 to 9/10/11/12", b(10, [9, 10, 11, 12])))
    W(li("No longer stacks with itself", t("DEL")))
    W(ul_close())

    # Ancient Prowler Shaman
    W(unit_header("Ancient Prowler Shaman", _NC_CDN + "prowler_shaman.png", label="Returning Ancient Melee Creep", general=False))
    W(ul_open())
    W(unit_sheet("prowler_shaman", changes={
        "Level": (5, t("MISC")), "Health": (1200, b(1200, 1400)), "XP": (95, b(95, 124)), "Gold": ("58-69", br(58, 69, 76, 80)),
        "BAT": ("1.5s", b(1.5, 2, l=True)), "Attack Speed": (100, b(100, 135)), "Attack Point": ("0.83s", b(0.83, 0.3, l=True)),
        "Turn Rate": (0.5, b(0.5, 0.9))},
        notes={"Attack Point": "These changes result in longer attack time, but smaller time between attacks, leaving overall DPS unchanged"}))
    W(li("Level increased from 5 to 6", t("MISC"), covered=True))
    W(li("Health increased from 1200 to 1400", b(1200, 1400), covered=True))
    W(li("XP Bounty increased from 95 to 124", b(95, 124), covered=True))
    W(li("Gold Bounty increased from 58-69 to 76-80", br(58, 69, 76, 80), covered=True))
    W(li("Base Attack Time increased from 1.5s to 2s", b(1.5, 2, l=True), covered=True))
    W(li("Base Attack Speed increased from 100 to 135", b(100, 135), covered=True))
    W(li("Attack Point decreased from 0.83s to 0.3s", b(0.83, 0.3, l=True), covered=True))
    W(li("Turn Rate improved from 0.5 to 0.9", b(0.5, 0.9), covered=True))
    W(ul_close())
    W(ability("Desecrate", icon_url="../icons/abilities/spawnlord_master_stomp.png"))
    W(ul_open())
    W(li("Number of enemy units in range required to trigger a cast increased from 1 to 3", b(1, 3, l=True)))
    W(ul_close())
    W(ability("Petrify", icon_url="../icons/abilities/spawnlord_master_freeze.png"))
    W(ul_open())
    W(li("DPS increased from 75 to 100", b(75, 100)))
    W(li("Duration decreased from 2s to 1.2/1.3/1.4/1.5s", b(2, [1.2, 1.3, 1.4, 1.5])))
    W(li("Damage Tick Interval decreased from 0.5s to 0.1s", b(0.5, 0.1, l=True)))
    W(li("Neutrals will autocast this ability only if the Ancient Prowler Shaman has less than 90% health at the start of the attack", t("MISC")))
    W(ul_close())

    # Other Creep changes (label — no own changes; sub-units follow)
    W(plain_header("Other Creep changes", dynamics=False))

    # Kobold
    W(unit_header("Kobold", _NC_CDN + "kobold.png"))
    W(ability("Prospecting Aura", icon_url="../icons/abilities/kobold_tunneler_prospecting.png"))
    W(ul_open())
    W(li("No longer unbreakable", t("NEW")))
    W(ul_close())

    # Ancient Thunderhide
    W(unit_header("Ancient Thunderhide", _NC_CDN + "big_thunder_lizard.png"))
    W(ability("Slam", icon_url="../icons/abilities/big_thunder_lizard_slam.png"))
    W(ul_open())
    W(li("Number of enemy units in range required to trigger a cast decreased from 4 to 3", b(4, 3, l=True)))
    W(ul_close())

    # ===== ITEM UPDATES =====
    W(section("Item Updates"))
    W(item_header("Block of Cheese"))
    # abilities before -> after — written by hand (owner 2026-10-17): the game's tooltip says only "Try me!" in both
    # patches. Values: items.txt 7.37e / 7.38 (shield 500, regen 100, idle 5, cast range 250 -> none, duration 5,
    # health_restore 3000, mana_restore 2000); what they mean: server.dll (a barrier against any damage, +100 per
    # second once 5 s pass without damage, duration x60 = minutes). 7.37e had no duration value.
    W(item_abilities_change(
        old=["Use: Scrumptious. Gives an allied hero Savory Shield: a 500 damage barrier that regenerates 100 per second after 5 seconds without taking damage. Cast Range: 250. Cooldown: 40s"],
        new=["Use: Scrumptious. Restores 3000 health and 2000 mana and gives you Savory Shield: a 500 damage barrier that regenerates 100 per second after 5 seconds without taking damage. Duration: 5 minutes. Cooldown: 40s"]))
    W(ul_open())
    W(li("Scrumptious can no longer be cast on an ally to give them the buff. However, item is still fully shareable", t("REWORK")))
    W(li("Scrumptious now restores 3000 health and 2000 mana when consumed", t("NEW")))
    W(li("Scrumptious' Savory Shield now has a 5 minute duration", t("REWORK")))
    W(ul_close())
    W(item_header("Bottle"))
    W(ul_open())
    W(li("No longer refills when carrier has a lingering fountain regeneration buff (carrier must physically be in the fountain)", t("DEL")))
    W(ul_close())
    W(item_header("Orb of Blight", old_title="Blight Stone"))
    W(ul_open())
    W(li("Lesser Corruption duration decreased from 8s to 3s", b(8, 3)))
    W(ul_close())
    W(item_header("Orb of Frost", new="New Basic Equipment Item", cost=250))
    W(ul_open())
    W(li("Passive: Frost. On attack, slows the enemy by 13% if the target is ranged and by 5% if the target is melee. Reduces target's incoming healing by 13%. Duration: 3s", t("NEW")))
    W(ul_close())
    W(item_header("Orb of Venom"))
    # abilities before -> after: the game's tooltips of each patch (patch/item_ability_text.py)
    W(item_abilities_change(
        old=["Passive: Poison Attack. Poisons the target, dealing 2 magical damage per second and slowing movement by -13% if the equipped hero is melee, or by -4% if they are ranged. Lasts for 2 seconds."],
        new=["Passive: Poison Attack. Poisons the target, dealing 10 magical damage per second. Lasts for 3 seconds. Cooldown: 9s"]))
    W(ul_open())
    W(li("Cost increased from 250 to 350", b(250, 350, l=True)))
    W(li("Poison Attack damage per second increased from 2 to 10", b(2, 10)))
    W(li("Poison Attack duration increased from 2s to 3s", b(2, 3)))
    W(li("Poison Attack now has a 9s cooldown", t("REWORK")))
    W(li("Poison Attack no longer slows movement speed", t("DEL")))
    W(ul_close())
    W(item_header("Sentry Ward"))
    W(ul_open())
    W(li("Restock Time decreased from 80s to 70s", b(80, 70, l=True)))
    W(li("True Sight radius increased from 1000 to 1050", b(1000, 1050)))
    W(ul_close())
    W(item_header("Smoke of Deceit"))
    W(ul_open())
    W(li("Added a visual indicator over the caster of the smoke.", t("QoL")))
    W(ul_close())
    W(item_header("Wind Lace"))
    W(ul_open())
    W(li("Movement Speed bonus decreased from +20 to +15", b(20, 15)))
    W(li("Cost decreased from 250 to 225", b(250, 225, l=True)))
    W(ul_close())
    W(item_header("Abyssal Blade", changed=True))
    W(auto_components_change("Abyssal Blade", "7.38"))
    # old values: game KV 7.37e (dotabuff/d2vpkr items.txt) — Damage unchanged, Strength 10 -> 26
    W(properties_change(
        old=[("",     "+35 Damage"),
             ("BUFF", "+10 Strength"),
             ("DEL",  "+250 Health"),
             ("DEL",  "+10 Health Regen")],
        new=[("",     "+35 Damage"),
             ("",     "+26 Strength", b(10, 26)),
             ("NEW",  "+25% Slow Resistance"),
             ("NEW",  "+25% Health and Lifesteal Amp")]))
    # abilities before -> after: the game's tooltips of each patch (patch/item_ability_text.py)
    W(item_abilities_change(
        old=["Active: Overwhelm. Stuns a target enemy unit for 1.6 seconds. Pierces Spell Immunity. Cast Range: 150. Mana Cost: 75. Cooldown: 35s",
             "Passive: Bash. Grants melee heroes a 25% chance on hit to stun the target for 1.2 seconds and deal 120 bonus physical damage. Bash chance for ranged heroes is 10%.",
             "Passive: Damage Block. Grants a 60% chance to block 70 damage from incoming attacks on melee heroes, and 35 damage on ranged."],
        new=["Active: Overwhelm. Stuns a target enemy unit for 1.6 seconds. Pierces Debuff Immunity. Cast Range: 150. Mana Cost: 75. Cooldown: 35s",
             "Passive: Bash. Grants melee heroes a 25% chance on hit to stun the target for 1.2 seconds and deal 120 bonus physical damage. Bash chance for ranged heroes is 10%."]))
    W(ul_open())
    W(li("Removed Damage Block ability", t("DEL"), extra=inline_note("Blocked 70 damage from melee / 35 from ranged attacks with a 60% chance")))
    W(ul_close())
    W(item_header("Arcane Boots"))
    W(ul_open())
    W(li("Replenish Mana renamed to Replenish", t("MISC"), extra=inline_note("To match the naming of Mekansm's Restore and Guardian Greaves' Mend")))
    W(ul_close())
    W(item_header("Battle Fury", changed=True))
    W(auto_components_change("Battle Fury", "7.38"))
    W(properties_change(old=[("NERF", "+65 Bonus Damage")], new=[("", "+50 Bonus Damage", b(65, 50))]))
    W(ul_open())
    W(li("Cleave damage to heroes decreased from 70% to 60%", b(70, 60)))
    W(li("Recipe cost increased from 450 to 600. Total cost decreased from 4100 to 3900", b([450, 4100], [600, 3900], l=True, slash=True, force_overall="buff")))
    W(ul_close())
    W(item_header("Bloodstone"))
    # abilities before -> after: the game's tooltips of each patch (patch/item_ability_text.py)
    W(item_abilities_change(
        old=["Active: Bloodpact. Increases Bloodstone's Spell Lifesteal by 4x. Lasts 5 seconds. Cooldown: 35s"],
        new=["Active: Bloodpact. Increases Bloodstone's Spell Lifesteal by 4x. Lasts 5 seconds. Dispel Type: Basic Dispel. Cooldown: 35s"]))
    W(ul_open())
    W(li("No longer provides +75 AoE radius increase", t("DEL")))
    W(li("Bloodpact now applies a basic dispel on cast", t("NEW")))
    W(ul_close())
    W(item_header("Bloodthorn"))
    # abilities before -> after: the game's tooltips of each patch (patch/item_ability_text.py)
    W(item_abilities_change(
        old=["Active: Soul Rend. Silences a target for 5 seconds. At the end of the silence, an additional 60% of all damage taken during the silence will be dealt to the target as magical damage. All attacks on the silenced target will deal additional damage equal to 50 if the attacker is a hero, and 25, if the attacker is a creep, and have True Strike. Cast Range: 900. Mana Cost: 125. Cooldown: 15s",
             "Passive: Pierce. Grants each attack a 40% chance to pierce through evasion and deal 60 bonus magical damage."],
        new=["Active: Soul Rend. Silences a target for 5 seconds. At the end of the silence, an additional 60% of all damage taken during the silence will be dealt to the target as magical damage. All attacks on the silenced target will deal additional damage equal to 50 if the attacker is a hero, and 25, if the attacker is a creep. Provides True Strike for your attacks and attacks from your controlled units against the silenced target. Cast Range: 900. Mana Cost: 125. Cooldown: 15s",
             "Passive: Pierce. Grants each attack a 40% chance to pierce through evasion and deal 60 bonus magical damage."]))
    W(ul_open())
    W(li("Soul Rend True Strike on the silenced target is now limited only to item owner and their controlled units", t("NERF"), extra=inline_note("Bonus damage is still applied for all attacks against the target, but True Strike doesn't affect your allies anymore")))
    W(li("Soul Rend silence visual above affected targets is now tinted red to better distinguish Bloodthorn's silence from other sources of silence", t("QoL")))
    W(ul_close())
    W(item_header("Boots of Bearing"))
    W(ul_open())
    W(li("Total cost decreased from 4275 to 4225 (due to Wind Lace cost decrease)", b(4275, 4225, l=True)))
    W(ul_close())
    W(item_header("Drum of Endurance"))
    W(auto_components_change("Drum of Endurance", "7.38"))
    # abilities before -> after: the game's tooltips of each patch (patch/item_ability_text.py)
    W(item_abilities_change(
        old=["Active: Endurance. Consumes a charge and gives +45 attack speed and +13% movement speed to nearby allies for 6 seconds. Comes with 8 charges. Radius: 1200. Cooldown: 30s",
             "Passive: Swiftness Aura. Grants 20 movement speed to allies. Radius: 1200."],
        new=["Active: Endurance. Gives +35 attack speed and +13% movement speed to nearby allies for 6 seconds. Radius: 1200. Cooldown: 45s",
             "Passive: Swiftness Aura. Grants 15 movement speed to allies. Radius: 1200."]))
    W(ul_open())
    W(li("Total cost decreased from 1650 to 1625 (due to Wind Lace cost decrease)", b(1650, 1625, l=True)))
    W(li("Endurance cooldown increased from 30s to 45s", b(30, 45, l=True)))
    W(li("Endurance bonus attack Speed decreased from 45 to 35", b(45, 35)))
    W(li("Swiftness Aura movement speed bonus decreased from 20 to 15", b(20, 15)))
    W(li("Endurance no longer uses charges", t("REWORK")))
    W(ul_close())
    W(item_header("Ethereal Blade"))
    W(ul_open())
    W(li("Ether Blast primary attribute multiplier for Universal heroes decreased from 60% to 45%", b(60, 45)))
    W(ul_close())
    W(item_header("Eul's Scepter of Divinity"))
    W(ul_open())
    W(li("Total cost decreased from 2625 to 2600 (due to Wind Lace cost decrease)", b(2625, 2600, l=True)))
    W(ul_close())
    W(item_header("Eye of Skadi", changed=True))
    W(auto_components_change("Eye of Skadi", "7.38"))
    W(ul_open())
    W(li("Recipe cost decreased from 1300 to 1050", b([1300, 5300], [1050, 5300], l=True, slash=True), extra=inline_note("Total cost unchanged at 5300")))
    W(ul_close())
    W(item_header("Hand of Midas"))
    W(ul_open())
    W(li("Transmute now grants a Madstone Bundle when used on a neutral creep", t("NEW")))
    W(ul_close())
    W(item_header("Heaven's Halberd", changed="Item Reworked"))
    W(auto_components_change("Heaven's Halberd", "7.38"))
    # old bonuses: game KV 7.37e (dotabuff/d2vpkr items.txt) — the whole stat set was replaced
    W(properties_change(
        old=[("DEL", "+20 Strength"),
             ("DEL", "+25% Evasion"),
             ("DEL", "+25% Slow Resistance"),
             ("DEL", "+25% Health and Lifesteal Amp")],
        new=[("NEW", "+275 Health"),
             ("NEW", "+6 Health Regen"),
             ("NEW", "+5 All Attributes")]))
    # abilities before -> after: the game's tooltips of each patch (patch/item_ability_text.py)
    W(item_abilities_change(
        old=["Active: Disarm. Prevents a target from attacking for 3 seconds on melee targets, and 5 seconds on ranged targets. Cast Range: 650. Mana Cost: 75. Cooldown: 18s"],
        new=["Active: Disarm. Prevents a target from attacking for 3 seconds on melee targets, and 4 seconds on ranged targets. Cast Range: 650. Mana Cost: 25. Cooldown: 18s",
             "Passive: Damage Block. Grants a 60% chance to block 60 damage from incoming attacks on melee heroes, and 30 damage on ranged."]))
    W(ul_open())
    # not in Valve's notes: ItemCost of both patches (the generator took "Mana Cost" for a price row, 2026-12-27)
    W(li("Total cost decreased from 3500 to 2600", b(3500, 2600, l=True)))
    W(li("Disarm can now be dispelled", t("NERF")))
    W(li("Disarm Mana Cost decreased from 75 to 25", b(75, 25, l=True)))
    W(li("Disarm Duration on Ranged heroes decreased from 5s to 4s", b(5, 4)))
    W(li("Passive: Damage Block. Grants a 60% chance to block 60 damage from attacks on melee heroes, and 30 on ranged", t("NEW")))
    W(ul_close())
    W(item_header("Gleipnir", changed="Item Reworked"))
    W(auto_components_change("Gleipnir", "7.38"))
    # +25 Attack Speed / +25 Damage: gone in the game's items.txt 7.37e -> 7.38, the notes kept quiet
    W(properties_change(old=[("BUFF", "+275 Health"), ("NERF", "+24 Intelligence"), ("DEL", "+25 Attack Speed"), ("DEL", "+25 Damage")], new=[("", "+450 Health", b(275, 450)), ("", "+15 Intelligence", b(24, 15)), ("NEW", "+75 AoE Bonus"), ("NEW", "+200 Mana")]))
    # abilities before -> after: the game's tooltips of each patch (patch/item_ability_text.py)
    W(item_abilities_change(
        old=["Active: Eternal Chains. Roots all enemies in a target 350 radius for 2 seconds and deals 165 damage. Cast Range: 1100. Mana Cost: 200. Cooldown: 18s",
             "Passive: Chain Lightning. Grants a 25% chance on attack to release a bolt of electricity that leaps between 4 targets within a 650 radius, dealing 140 magical damage to each. Lightning proc pierces evasion. Deals 150% damage to illusions."],
        new=["Active: Eternal Chains. Roots all enemies in a 350 radius for 2 seconds. Cast Range: 1100. Mana Cost: 100. Cooldown: 18s"]))
    W(ul_open())
    W(li("Eternal Chains Mana Cost decreased from 200 to 100", b(200, 100, l=True)))
    W(li("Recipe cost increased from 550 to 1100. Total cost decreased from 5750 to 4550", b([550, 5750], [1100, 4550], l=True, slash=True, force_overall="buff")))
    W(li("Eternal Chains radius decreased from 350 to 275 (effective spell radius unchanged due to item's built-in AoE Bonus)", t("MISC")))
    W(li("Eternal Chains no longer deals damage", t("DEL")))
    W(li("Removed Chain Lightning ability", t("DEL")))
    W(ul_close())
    W(item_header("Mage Slayer", changed=True))
    W(auto_components_change("Mage Slayer", "7.38"))
    W(properties_change(old=[("NERF", "+45 Attack Speed"), ("DEL", "+10 Intelligence")], new=[("", "+30 Attack Speed", b(45, 30)), ("NEW", "+5 Health Regen"), ("NEW", "+8 Damage")]))
    W(ul_open())
    W(li("Total cost decreased from 2825 to 2800", b(2825, 2800, l=True)))
    W(ul_close())
    W(item_header("Mask of Madness"))
    W(ul_open())
    W(li("Berserk bonus Movement Speed decreased from 30 to 25", b(30, 25)))
    W(ul_close())
    W(item_header("Orb of Corrosion", changed="Item Reworked"))
    W(auto_components_change("Orb of Corrosion", "7.38"))
    # old bonus stats from the 7.37e tooltips (d2vpkr abilities_english: "+$armor", "+$attack" = armor 3, attack_speed 25)
    W(properties_change(old=[("DEL", "+3 Armor"), ("DEL", "+25 Attack Speed")], new=[("NEW", "+8 Agility")]))
    # abilities before -> after: the game's tooltips of each patch (patch/item_ability_text.py)
    W(item_abilities_change(
        old=["Passive: Corrosion. Dealing 5 damage per second, and slowing movement by 13% if the equipped hero is melee, or by 4% if they are ranged and reduces heals, health regeneration, lifesteal and spell lifesteal by 20%. Affects Buildings. Lasts for 3 seconds."],
        new=["Passive: Corrosion. Your attacks reduce the target's armor by -3, slows their movement by -16% (-6% against melee targets), and reduces heals, health regeneration, lifesteal and Spell lifesteal by 16% for 3 seconds."]))
    W(ul_open())
    W(li("Total cost increased from 875 to 1000", b(875, 1000, l=True)))
    W(li("Passive: Corrosion. On attack, slows the enemy by 16% if the target is ranged and by 6% if the target is melee. Also reduces the target's incoming healing by 16% and their armor by 3. Duration: 3s "
         + info_tip("Armor reduction does not stack with its components, Desolator, or Stygian Desolator."), t("REWORK")))
    W(ul_close())
    W(item_header("Phylactery"))
    # abilities before -> after: the game's tooltips of each patch (patch/item_ability_text.py)
    W(item_abilities_change(
        old=["Passive: Empower Spell. The next Unit Target spell you cast on an enemy deals a separate 150 bonus damage to the target, and slows them by 50% for 1.5s. Cooldown: 6s"],
        new=["Passive: Empower Spell. The next Unit Target spell you cast on an enemy deals a separate 150 bonus damage to the target and slows them by 30% for 3s. Cooldown: 12s"]))
    W(ul_open())
    W(li("Empower Spell cooldown increased from 6s to 12s", b(6, 12, l=True)))
    W(li("Empower Spell movement slow decreased from 50% to 30%", b(50, 30)))
    W(li("Empower Spell slow duration increased from 1.5s to 3s", b(1.5, 3)))
    W(ul_close())
    W(item_header("Khanda", changed="Item Reworked"))
    W(auto_components_change("Khanda", "7.38"))
    W(properties_change(old=[("DEL", "+50 Damage")], new=[("NEW", "+8 Mana Regen")]))
    # abilities before -> after: the game's tooltips of each patch (patch/item_ability_text.py)
    W(item_abilities_change(
        old=["Passive: Empower Spell. The next Unit Target spell you cast on an enemy deals 150 + 60% of your attack damage as bonus damage to the target, and slows them by 50% for 1.5s. Cooldown: 6s",
             "Passive: Critical Strike. Grants each attack a 30% chance to deal 160% damage."],
        new=["Passive: Empower Spell. The next Unit Target spell you cast on an enemy deals a separate 250 additional damage and applies a debuff that slows the target by 30% and disables their passives for 3s. Cooldown: 12s"]))
    W(ul_open())
    W(li("Recipe cost increased from 500 to 1500. Total cost increased from 5100 to 5900", b([500, 5100], [1500, 5900], l=True, slash=True)))
    W(li("Empower Spell bonus damage increased from 150 to 250", b(150, 250)))
    W(li("Empower Spell movement Slow decreased from 50% to 30%", b(50, 30)))
    W(li("Empower Spell debuff Duration increased from 1.5s to 3s", b(1.5, 3)))
    W(li("Empower Spell cooldown increased from 6s to 12s", b(6, 12, l=True)))
    W(li("Removed Critical Strike ability", t("DEL")))
    W(li("Empower Spell no longer deals attack damage", t("DEL")))
    W(li("Empower Spell now applies Break to the target, disabling their passive abilities for the duration", t("NEW")))
    W(ul_close())
    W(item_header("Revenant's Brooch", changed="Item Reworked"))
    W(auto_components_change("Revenant's Brooch", "7.38"))
    # old bonus stats from the 7.37e tooltips (d2vpkr: bonus_damage 70, spell_lifesteal 20)
    W(properties_change(old=[("NERF", "+70 Damage"), ("NERF", "+20% Spell Lifesteal")], new=[("", "+35 Damage", b(70, 35)), ("", "+16% Spell Lifesteal", b(20, 16))]))
    # abilities before -> after: the game's tooltips of each patch (patch/item_ability_text.py)
    W(item_abilities_change(
        old=["Toggle: Phantom Province. When enabled, attacks cost 50 mana, deal magical damage, and can hit ethereal units, but cannot crit."],
        new=["Passive: Phantom Critical. Grants each attack a 30% chance to deal an additional 80% of the attack's damage as bonus magic damage."]))
    W(ul_open())
    W(li("Total cost decreased from 4900 to 3300", b(4900, 3300, l=True)))
    W(li("Removed Phantom Province ability", t("DEL")))
    W(li("Passive: Phantom Critical. Grants each attack a 30% chance to deal bonus magical damage equal to 80% of the attack's damage", t("NEW"), extra=inline_note("This is considered a Critical Strike for other sources of Critical Strikes. This ability has no effect on buildings")))
    W(ul_close())
    W(item_header("Sange and Yasha"))
    W(ul_open())
    W(li("Status Resistance bonus decreased from +25% to +20%", b(25, 20)))
    W(ul_close())
    W(item_header("Shadow Blade", changed=True))
    W(auto_components_change("Shadow Blade", "7.38"))
    W(properties_change(old=[("BUFF", "+20 Bonus Damage")], new=[("", "+25 Bonus Damage", b(20, 25))]))
    W(ul_open())
    W(li("Total cost increased from 3000 to 3350", b(3000, 3350, l=True)))
    W(ul_close())
    W(item_header("Silver Edge"))
    W(auto_components_change("Silver Edge", "7.38"))
    W(properties_change(old=[("BUFF", "+60 Bonus Damage")], new=[("", "+70 Bonus Damage", b(60, 70))]))
    W(ul_open())
    W(li("Total cost increased from 5450 to 5800 due to Shadow Blade Changes", b(5450, 5800, l=True)))
    W(ul_close())
    W(item_header("Solar Crest"))
    W(ul_open())
    W(li("Total cost decreased from 2600 to 2575 (due to Wind Lace cost decrease)", b(2600, 2575, l=True)))
    W(ul_close())
    W(item_header("Tranquil Boots"))
    W(ul_open())
    W(li("Total cost decreased from 925 to 900 (due to Wind Lace cost decrease)", b(925, 900, l=True)))
    W(ul_close())
    W(item_header("Wind Waker"))
    W(ul_open())
    W(li("Total cost decreased from 6825 to 6800 (due to Wind Lace cost decrease)", b(6825, 6800, l=True)))
    W(ul_close())
    W(item_header("Witch Blade", changed=True))
    W(auto_components_change("Witch Blade", "7.38"))
    W(ul_open())
    W(li("Recipe cost decreased from 600 to 250", b([600, 2775], [250, 2775], l=True, slash=True), extra=inline_note("Total cost unchanged at 2775")))
    W(ul_close())

    # ===== NEUTRAL ITEM UPDATES =====
    W(section("Neutral Item Updates"))

    W(plain_header("Neutral Crafting", dynamics=False, sublabel=True, new="New mechanic"))
    W(ul_open())
    W(li("Neutral Stash has been removed", t("DEL")))
    W(li("Neutral creeps no longer drop Neutral Tokens", t("DEL")))
    W(li("Neutral Items can no longer be dropped or moved to the hero’s backpack", t("DEL")))
    W(mech_story(
        "When available, fully clearing a Neutral Creep Camp provides the player with Madstone. Collecting enough Madstone "
        "allows the player to craft a Neutral Item by selecting one Artifact and one Enchantment."))
    W(li("When available, fully clearing a Neutral Creep Camp provides the player with Madstone", t("NEW"), covered=True))
    W(li("Collecting enough Madstone allows the player to craft a Neutral Item by selecting one Artifact and one Enchantment", t("NEW"), covered=True))
    W(ul_close())

    W(plain_header("Obtaining Madstone", dynamics=False, sublabel=True, new="New mechanic"))
    W(ul_open())
    W(mech_story(
        "Fully clearing a Neutral Creep Camp provides Madstone for the killing player’s team. The player who collects the "
        "Madstone receives <b>2</b> and <b>1</b> is given to a random teammate; clearing an Ancient Creep Camp provides "
        "<b>3</b> to the killer and <b>2</b> are split between random teammates. Dropped Madstone is automatically collected "
        "if there are no enemy heroes within an <b>800 unit</b> radius of the last creep to die and there is an allied hero "
        "within <b>1200 units</b> of the dead creep. Otherwise, it is left on the ground where the creep died and can be "
        "collected by either team, and automatically expires after <b>20 seconds</b>. If the player who collects the "
        "Madstone is already at their limit (more info below), all of their Madstone is also evenly split between teammates."))
    W(li("Fully clearing a Neutral Creep Camp provides Madstone for the killing player’s team", t("NEW"), covered=True))
    W(li("The player who collects the Madstone receives 2 and 1 is given to a random teammate", t("NEW"), covered=True, extra=inline_note("Clearing an Ancient Creep Camp provides 3 to the killer and 2 are split between random teammates")))
    W(li("Dropped Madstone is automatically collected if there are no enemy heroes within an 800 unit radius of the last creep to die and there is an allied hero within 1200 units of the dead creep. Otherwise, it is left on the ground where the creep died and can be collected by either team", t("NEW"), covered=True, extra=inline_note("Dropped Madstone automatically expires after 20 seconds")))
    W(li("If the player who collects the Madstone is already at their limit (more info below), all of their Madstone is also evenly split between teammates", t("NEW"), covered=True))
    W(ul_close())

    W(plain_header("Item Tiers", dynamics=False, sublabel=True, new="New mechanic"))
    W(ul_open())
    W(mech_story(
        "Neutral Items are now composed of two parts: Artifacts & Enchantments. Artifacts are the ability of the item and "
        "can be passive and/or active. Enchantments provide passive stats and attributes to items. Similar to the previous "
        "Neutral Item System, items are arranged by Tiers: each Tier is only available past a specific point in time, each "
        "Artifact belongs to a single tier, and Enchantments have multiple levels and can be found in multiple tiers."))
    W(li("Neutral Items are now composed of two parts: Artifacts & Enchantments", t("NEW"), covered=True, extra=inline_note("Artifacts are the ability of the item and can be passive and/or active<br>Enchantments provide passive stats and attributes to items")))
    W(li("Similar to the previous Neutral Item System, items are arranged by Tiers", t("NEW"), covered=True, extra=inline_note("Each Tier is only available past a specific point in time<br>Each Artifact belongs to a single tier<br>Enchantments have multiple levels and can be found in multiple tiers")))
    W(ul_close())

    W(plain_header("Crafting", dynamics=False, sublabel=True, new="New mechanic"))
    W(ul_open())
    W(mech_story(
        "When crafting, players are given a choice of <b>4 Artifacts</b> and <b>4 Enchantments</b> and choose one of each. "
        "Artifacts will provide 3 options from the current tier and the last option will be to keep the current Artifact; "
        "for Tier 1, players are given 4 random choices since they have no neutral item. Enchantments will provide 4 options "
        "from the current tier with no option to keep the current Enchantment. Given that Enchantments exist across multiple "
        "Tiers, it is possible that players can get the same Enchantment multiple Tiers in a row, but it is not guaranteed. "
        "Crafting a Neutral Item replaces the existing Neutral Item, if there is one. Players must craft a Tier 1 Neutral "
        "Item before they can craft a Tier 2 Neutral Item, a Tier 2 before a Tier 3, etc.",
        table=mech_table(["Crafting", "Madstone"], [
            ["Tier 1", "<b>5</b>"],
            ["Tier 2, 3, 4, or 5", "<b>10</b>"],
            ["Recrafting Tier 5", "<b>20</b> the first time, then <b>30</b>, etc"]])))
    W(li("When crafting, players are given a choice of 4 Artifacts and 4 Enchantments and choose one of each", t("NEW"), covered=True, extra=inline_note("Artifacts will provide 3 options from the current tier and the last option will be to keep the current Artifact — For Tier 1, players are given 4 random choices since they have no neutral item<br>Enchantments will provide 4 options from the current tier with no option to keep the current Enchantment — Given that Enchantments exist across multiple Tiers, it is possible that players can get the same Enchantment multiple Tiers in a row, but it is not guaranteed")))
    W(li("Crafting a Neutral Item replaces the existing Neutral Item, if there is one", t("NEW"), covered=True))
    W(li("Players must craft a Tier 1 Neutral Item before they can craft a Tier 2 Neutral Item", t("NEW"), covered=True, extra=inline_note("And a Tier 2 before a Tier 3, etc")))
    W(li("Crafting a Tier 1 Neutral Item takes 5 Madstone", t("NEW"), covered=True))
    W(li("Crafting Tier 2, 3, 4, or 5 Neutral Items takes 10 Madstone", t("NEW"), covered=True, extra=inline_note("Tier 5 Neutral Items can be recrafted for an escalating 10 Madstone cost — The first time a Tier 5 Neutral Item is recrafted the cost is 20 Madstone, then 30 Madstone, etc")))
    W(ul_close())

    W(plain_header("Madstone Limits", dynamics=False, sublabel=True, new="New mechanic"))
    W(ul_open())
    W(mech_story(
        "Players are limited in the amount of Madstone they can obtain at any given point in time. At specific intervals, "
        "the limit will increase enough to allow players to craft the next Tier of Neutral Items.",
        table=mech_table(["Time", "Madstone Cap", "Enough for"], [
            ["Start of the game", "<b>0</b>", "No Madstone will drop from killed creep camps"],
            ["5:00", "<b>5</b>", "Tier 1 Neutral Item"],
            ["15:00", "<b>15</b>", "Tier 2 Neutral Item"],
            ["25:00", "<b>25</b>", "Tier 3 Neutral Item"],
            ["35:00", "<b>35</b>", "Tier 4 Neutral Item"],
            ["60:00", "<b>45</b>", "Tier 5 Neutral Item"],
            ["70:00", "No cap", "Recrafting the Tier 5 Neutral Item infinite times"]], wide_last=True)))
    W(li("Players are limited in the amount of Madstone they can obtain at any given point in time", t("NEW"), covered=True))
    W(li("At specific intervals, the limit will increase enough to allow players to craft the next Tier of Neutral Items", t("NEW"), covered=True, extra=inline_note("At the start of the game, the Madstone Cap is 0 — No Madstone will drop from killed creep camps<br>At 5:00, the Madstone Cap is increased to 5 — This is enough to craft a Tier 1 Neutral Item<br>At 15:00, the Madstone Cap is increased to 15 — This is enough to craft a Tier 2 Neutral Item<br>At 25:00, the Madstone Cap is increased to 25 — This is enough to craft a Tier 3 Neutral Item<br>At 35:00, the Madstone Cap is increased to 35 — This is enough to craft a Tier 4 Neutral Item<br>At 60:00, the Madstone Cap is increased to 45 — This is enough to craft a Tier 5 Neutral Item<br>At 70:00, the Madstone Cap is removed and players can collect infinite Madstone — This is so that the player can recraft their Tier 5 Neutral Item infinite times")))
    W(ul_close())

    W(plain_header("Turbo", dynamics=False, sublabel=True, new="New mechanic"))
    W(ul_open())
    W(mech_story(
        "Madstone Availability times are halved in Turbo, so Tier 1 items are available starting at <b>2:30</b>. Collecting "
        "Madstone results in <b>3</b> Madstone for the player and <b>2</b> for their team; Ancient Creep Camps give <b>4</b> "
        "Madstone for the primary player and <b>3</b> for their team."))
    W(li("Madstone Availability times are halved in Turbo", t("NEW"), covered=True, extra=inline_note("Tier 1 items are available starting at 2:30")))
    W(li("Collecting Madstone results in 3 Madstone for the player and 2 for their team", t("NEW"), covered=True, extra=inline_note("Ancient Creep Camps give 4 Madstone for the primary player and 3 for their team")))
    W(ul_close())

    W(plain_header("List of Neutral Artifacts", dynamics=False, sublabel=True))
    W(item_header("Mana Draught", new="New Tier 1 Artifact"))
    W(ul_open())
    W(li("Passive: Fill Up. Cooldown speed is increased by 30% while in water", t("NEW")))
    W(li("Active: Bottoms Up. Restores 60 Mana + 2% of the caster's max mana over 6 seconds. Taking damage from an enemy hero or Roshan ends the effect early. Can be shared similarly to Bottle, with the effect still dependent on caster's mana. Cast Range: 650. No Mana Cost. Cooldown: 40s", t("NEW")))
    W(ul_close())
    W(item_header("Occult Bracelet", new="Now a Tier 1 Artifact"))
    W(ul_open())
    W(li("Passive: Rites of Eloshar. Each time the wearer is attacked, they gain a stack of 0.4 mana regen, up to 5 stacks. Stacks last up to 5 seconds"))
    W(ul_close())
    W(item_header("Orb of Destruction", new="Now a Tier 1 Artifact"))
    W(ul_open())
    W(li("Passive: Impeding Corruption. Attacks reduce the target's armor by 2 and slow their movement by 10% if the wearer is melee, or 5% if they are ranged. Lasts 5 seconds"))
    W(ul_close())
    W(item_header("Pig Pole", new="Now a Tier 1 Artifact"))
    W(ul_open())
    W(li("Active: Pig, Out! Turn your hero into a critter for 4 seconds and give them +15% Movement Speed. No Mana Cost. Cooldown: 25s"))
    W(ul_close())
    W(item_header("Pollywog Charm", new="New Tier 1 Artifact"))
    W(ul_open())
    W(li("Active: Ribbit. Increases an ally's health regeneration by 8 for 10 seconds. While in water, the blessed unit also moves 10% faster. Cast Range: 1000. Mana Cost: 40. Cooldown: 45s", t("NEW")))
    W(ul_close())
    W(item_header("Ripper's Lash", new="New Tier 1 Artifact"))
    W(ul_open())
    W(li("Active: Flay. Embed thorns into all enemies in a 200 unit AoE. For the next 10 seconds, when they are attacked they take additional physical damage. Hero Attacks do +12 Damage, Non-Hero Attacks do +4. Cast Range: 700. No Mana Cost. Cooldown: 30s", t("NEW")))
    W(ul_close())
    W(item_header("Spark of Courage", new="Now a Tier 1 Artifact"))
    W(ul_open())
    W(li("Passive: Courage. Provides +10 damage when the hero is above 50% health, and +5 armor when they are below that threshold"))
    W(ul_close())
    W(item_header("Trusty Shovel", new="Now a Tier 1 Artifact"))
    W(ul_open())
    W(li("Active: Dig. Channel for 1 second to dig up a Bounty Rune, Healing Salve, an Enchanted Mango, or a Kobold. Digging in a river always digs up a Water Rune. Cast Range: 250. No Mana Cost. Cooldown: 60s"))
    W(ul_close())
    W(item_header("Brigand's Blade", new="Returning Tier 2 Artifact"))
    W(ul_open())
    W(li("Passive: Dark Mercy. Wielder's attacks deal 3 more damage to enemies for each 5% HP they are missing", t("NEW")))
    W(ul_close())
    W(item_header("Essence Ring", new="Returning Tier 2 Artifact"))
    W(ul_open())
    W(li("Active: Life Essence. Increases current and maximum health by 240 for 15 seconds. Mana Cost: 150. Cooldown: 25s", t("NEW")))
    W(ul_close())
    W(item_header("Gossamer Cape", new="Now a Tier 2 Artifact"))
    W(ul_open())
    W(li("Passive: Sixth Sense. Wielder automatically dodges an attack from an enemy hero every 6 seconds"))
    W(ul_close())
    W(item_header("Iron Talon", new="Now a Tier 2 Artifact"))
    W(ul_open())
    W(li("Active: Chop. Targets a non-player enemy unit to remove 80% of its current HP or instantly destroys the targeted tree. Cast Range: 350. No Mana Cost. 20s Cooldown when used on creeps, 4s Cooldown when used on trees"))
    W(ul_close())
    W(item_header("Searing Signet", new="New Tier 2 Artifact"))
    W(ul_open())
    W(li("Passive: Burn Through. Instances of 40 magical damage or more set enemies on fire for 5 seconds, causing them to take 15 magical damage per second. This effect doesn't stack. Doesn't affect buildings. Tick rate: 0.25s. Total damage: 75. No Cooldown", t("NEW")))
    W(ul_close())
    W(item_header("Tumbler's Toy", new="Returning Tier 2 Artifact"))
    W(ul_open())
    W(li("Active: Vault. Propels your hero forward 300 units. Can't be used within 3 seconds if its owner receives damage from a player source. No Mana Cost. Cooldown: 15s", t("NEW")))
    W(ul_close())
    W(item_header("Gale Guard", new="New Tier 3 Artifact"))
    W(ul_open())
    W(li("Active: Cyclonic Shield. Envelops caster in 400 All Damage Barrier that blocks 75% of incoming damage and lasts for up to 10s. While active, the barrier also provides 50% Slow Resistance. No Mana Cost. Cooldown: 30s", t("NEW")))
    W(ul_close())
    W(item_header("Gunpowder Gauntlet", new="New Tier 3 Artifact"))
    W(ul_open())
    W(li("Passive: Beat the Crowd. Your next attack splashes to all enemies in a 250 unit radius for 50% of the attack's damage. Original target isn't affected by the splash, but takes an additional 120 magic damage instead. Cooldown: 6s", t("NEW")))
    W(ul_close())
    W(item_header("Nemesis Curse", new="Now a Tier 3 Artifact"))
    W(ul_open())
    W(li("Passive: Glass Cannon. The owner takes 8% more damage from all sources"))
    W(li("Passive: Glassify. When attacking a hero, apply a debuff increasing the damage received by that hero by 12% for 5 seconds. Only one target can be affected by Glassify at the same time"))
    W(ul_close())
    W(item_header("Ninja Gear", new="Now a Tier 3 Artifact"))
    W(ul_open())
    W(li("Active: Solitary Disguise. Cast Smoke of Deceit on yourself only that lasts for up to 15 seconds. No Mana Cost. Cooldown: 60s"))
    W(ul_close())
    W(item_header("Serrated Shiv", new="New Tier 3 Artifact"))
    W(ul_open())
    W(li("Passive: Gut 'Em. Attacks have a 20% Chance to have True Strike and deal 10% of the target's current health as bonus physical damage. Procs against Roshan always deal fixed 200 bonus damage. Illusions may create the proc effect, but deal no additional damage. Cooldown: 1s", t("NEW")))
    W(ul_close())
    W(item_header("Whisper of the Dread", new="Now a Tier 3 Artifact"))
    W(ul_open())
    W(li("Passive: Tunnel Vision. Equipped Hero has their daytime vision reduced by 15% but their Spell damage increased by 10%"))
    W(ul_close())
    W(item_header("Ceremonial Robe", new="Now a Tier 4 Artifact"))
    W(ul_open())
    W(li("Passive: Ceremonial Aura. Lowers enemy Status Resistance by 10% and Magic Resistance by 10% in a 1200 unit radius"))
    W(ul_close())
    W(item_header("Crippling Crossbow", new="New Tier 4 Artifact"))
    W(ul_open())
    W(li("Active: Hobble. Hits an enemy for 75 damage, then slows their movement speed by 80% and reduces their health restoration by 40% for 4 seconds. Slow fades over the duration of the debuff, while the health restoration penalty is constant for the duration. Cast Range: 600. Mana Cost: 75. Cooldown: 12s", t("NEW")))
    W(ul_close())
    W(item_header("Magnifying Monocle", new="New Tier 4 Artifact"))
    W(ul_open())
    W(li("Passive: Keen Eye. Increases Cast Range by 125 and Attack Range by 100 (Melee & Ranged). Taking over 25 damage from a player controlled source or Roshan disables this effect for 3s", t("NEW")))
    W(ul_close())
    W(item_header("Mind Breaker", new="Now a Tier 4 Artifact"))
    W(ul_open())
    W(li("Passive: Silence Strike. The next attack silences the hit enemy for 2 seconds. Cooldown: 12s"))
    W(ul_close())
    W(item_header("Ogre Seal Totem", new="Now a Tier 4 Artifact"))
    W(ul_open())
    W(li("Active: Ogre Seal Flop. Flop forward like an ogre seal 2 times, dealing 250 damage and slowing enemies in a 275 radius by 100% for 1.5s on each bounce. 400 bounce distance. Mana Cost: 25. Cooldown: 40s"))
    W(ul_close())
    W(item_header("Pyrrhic Cloak", new="New Tier 4 Artifact"))
    W(ul_open())
    W(li("Active: Retribution. Mark an enemy unit for 6 seconds. 60% of all damage dealt to the caster is reflected to the marked unit as physical damage. Cast Range: 800. No Mana Cost. Cooldown: 40s", t("NEW")))
    W(ul_close())
    W(item_header("Book of the Dead", new="Now a Tier 5 Artifact"))
    W(ul_open())
    W(li("Active: Greater Demonic Summoning. Summon 2 demonic warriors and 2 demonic archers that last 75 seconds. The Warrior burns mana every hit, reveals invisible units, and deals magical damage to whoever kills it. The Archer has a basic dispel ability with a slow and a passive movement aura. No Mana Cost. Cooldown: 80s", extra=inline_note("Removed mention of a certain removed item. Alt-notes specify warrior's and archer's stats")))
    W(ul_close())
    W(item_header("Fallen Sky", new="Returning Tier 5 Artifact"))
    W(ul_open())
    W(li("Active: Fallen Sky. Transforms wielder into a meteor that strikes the target 315 radius area after 1s flight. All hit enemy units and are stunned for 1.6s, dealt 150 impact damage and set on fire for 6s, which deals 60 magical damage every 1s. Affects Buildings. Impact damage for buildings is reduced by 50%. Cast Range: 1200. No Mana Cost. Cooldown: 15s", t("NEW")))
    W(ul_close())
    W(item_header("Magic Lamp", new="Now a Tier 5 Artifact"))
    W(ul_open())
    W(li("Passive: Rejuvenate. When the wearer's health falls below 20%, they will receive a hard dispel and be healed for 1500 health. Cooldown: 75s"))
    W(ul_close())
    W(item_header("Minotaur Horn", new="Returning Tier 5 Artifact"))
    W(ul_open())
    W(li("Active: Lesser Avatar. Applies a basic dispel. Grants 50% Magic resistance and immunity to pure and reflected damage for 2s. For the duration of the effect, any negative effect from enemy spells has no effect. No Mana Cost. Cooldown: 40s", t("NEW")))
    W(ul_close())
    W(item_header("Pirate Hat", changed="Reworked Tier 5 Artifact"))
    # old stats and abilities: the game's files of 7.37e (patch/item_ability_text.py); Valve's note names only the new ones
    W(properties_change(old=[("DEL", "+150 Attack Speed"), ("DEL", "+15 Movement Speed")], new=[]))
    W(item_abilities_change(
        old=["Active: Dig. Channel for 1 second. Always finds a Bounty Rune! Cast Range: 250. Cooldown: 40s"],
        new=["Passive: Plunder. Steals 150 gold from enemy heroes that die within 1200 units. If the wearer of the hat is the killer, there is no range limit and an additional 150 gold is stolen",
             "Passive: Buried Treasure. Gold loss on death is reduced by 100%"]))
    W(item_header("Spider Legs", new="Returning Tier 5 Artifact"))
    W(ul_open())
    W(li("Active: Skitter. Grants 20% Movement Speed, 50% Turn Rate Improvement, and Free Pathing for 10 seconds. Walking over trees causes them to be destroyed. No Mana Cost. Cooldown: 20s", t("NEW")))
    W(ul_close())
    W(item_header("Stygian Desolator", new="Now a Tier 5 Artifact"))
    W(ul_open())
    W(li("Passive: Greater Corruption. Your attacks reduce the target's armor by 13 for 7 seconds"))
    W(ul_close())
    W(item_header("Unrelenting Eye", new="New Tier 5 Artifact"))
    W(ul_open())
    W(li("Passive: Relentless. Provides 100% Slow Resistance. This bonus is reduced by 20% for every enemy hero within 300 units", t("NEW")))
    W(ul_close())

    W(plain_header("List of Neutral Enchantments", dynamics=False, sublabel=True))
    W(enchant_list_head())
    W(enchant_row("Alert", [("Attack Speed", ["+10", "+15", "+20", "+25"], False), ("Bonus Night Vision", ["+0", "+150", "+225", "+300"], False)], [1, 2, 3, 4]))
    W(enchant_row("Brawny", [("Health", ["+125", "+175", "+225", "+275"], False), ("Health Regeneration", ["+0", "+4", "+8", "+12"], False)], [1, 2, 3, 4]))
    W(enchant_row("Mystical", [("Mana Regeneration", ["+1", "+2", "+3", "+4"], False), ("Magic Resistance", ["+0%", "+10%", "+16%", "+22%"], False)], [1, 2, 3, 4]))
    W(enchant_row("Quickened", [("Movement Speed", ["+15", "+20", "+25", "+30"], False), ("Mana", ["+0", "+100", "+160", "+220"], False)], [1, 2, 3, 4]))
    W(enchant_row("Tough", [("Damage", ["+5", "+8", "+11", "+14"], False), ("Armor", ["+0", "+4", "+7", "+10"], False)], [1, 2, 3, 4]))
    W(enchant_row("Vast", [("Attack Range (Melee & Ranged)", ["+60", "+90"], False)], [2, 3]))
    W(enchant_row("Greedy", [("GPM", ["+75", "+100"], False), ("Mana", ["+200", "+250"], False), ("Attack Damage", ["-30", "-60"], True)], [2, 3]))
    W(enchant_row("Keen-eyed", [("Cast Range", ["+125", "+135"], False), ("Mana Regeneration", ["+1", "+1.5"], False), ("Maximum Mana", ["-15%"], True)], [2, 3]))
    W(enchant_row("Vampiric", [("Lifesteal", ["+12%", "+16%", "+20%"], False), ("Spell Lifesteal", ["+8%", "+12%", "+16%"], False)], [2, 3, 4]))
    W(enchant_row("Timeless", [("Debuff Amplification", ["+10%", "+15%"], False), ("Spell Amplification", ["+10%", "+20%"], False)], [4, 5]))
    W(enchant_row("Titanic", [("Base Attack Damage", ["+15%", "+25%"], False), ("Status Resistance", ["+10%", "+15%"], False)], [4, 5]))
    W(enchant_row("Crude", [("Slow Resistance", ["+20%", "+30%"], False), ("Base Attack Time", ["-12%", "-18%"], False), ("Intelligence", ["-15%"], True)], [4, 5]))
    W(enchant_row("Boundless", [("Attack Range (Melee & Ranged)", ["+150"], False), ("Cast Range", ["+350"], False)], [5]))
    W(enchant_row("Evolved", [("Primary Stat", ["+40"], False)], [5]))
    W(enchant_row("Feverish", [("Cooldown Reduction", ["+15%"], False), ("Mana Cost/Mana Loss Increase", ["+10%"], True)], [5]))
    W(enchant_row("Wise", [("Experience per Minute", ["+600"], False)], [5]))
    W(enchant_row("Audacious", [("Attack Speed", ["+100"], False), ("Magic Attack Damage", ["+80"], False), ("Incoming Damage", ["+10%"], True)], [5]))
    W(enchant_row("Fleetfooted", [("Movement Speed", ["+115"], False)], [5]))

    # ===== HERO UPDATES =====
    W(section("Hero Updates"))

    # Abaddon
    W(hero_header("Abaddon"))
    W(ul_open())
    W(hero_stat_card())
    W(li("Base Damage increased by 26", bstat_h("Abaddon", "AttackDamageMin", "7.37e", 26), extra=note_box(hero="Abaddon", field="AttackDamageMin", before_patch="7.37e")))
    W(li("Base Intelligence decreased from 19 to 18", b(19, 18)))
    W(li("Damage at level 1 increased by 10 (from 40-50 to 50-60)", br(40, 50, 50, 60)))
    W(li("Strength gain increased from 2.2 to 2.6", b(2.2, 2.6)))
    W(li("Agility gain increased from 1.3 to 1.5", b(1.3, 1.5)))
    W(li("Intelligence gain increased from 1.6 to 2", b(1.6, 2)))
    W(li("Damage gain per level decreased from +3.6 to +2.7", b(3.6, 2.7)))
    W(li("Damage at level 30 decreased by 25 (from 173-183 to 148-158)", br(173, 183, 148, 158)))
    W(ul_close())
    W(facet_header("abaddon_the_quickening"))
    W(ul_open())
    W(li("Cooldown reduction per hero death increased from 4s to 6s", b(4, 6)))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 10 Talent +15% Curse of Avernus Movement Slow replaced with +10% Withering Mist Healing Reduction", t("SWAP")))
    W(ul_close())

    # Alchemist
    W(hero_header("Alchemist"))
    W(new_facet("alchemist_dividends", desc=[
        "Greevil's Greed: Alchemist gains +75 GPM for each Aghanim's Scepter he has granted to allies" + " " + inline_note("Alchemist consuming his own Aghanim's Scepter will grant Dividends"),
    ]))
    W(ability("Greevil's Greed", slug="alchemist_goblins_greed"))
    W(ul_open())
    W(li("Aghanim's Scepter granting moved from Chemical Rage to Greevil's Greed", t("REWORK")))
    W(li("Aghanim's Scepter granting range increased from 600 to Global", t("BUFF")))
    W(li("Aghanim's Scepter granting is now announced to all allies and spectators", t("QoL")))
    W(ul_close())
    W(ability("Acid Spray", slug="alchemist_acid_spray"))
    W(ul_open())
    W(li("Now applies 1 Corrosive Weaponry stack with each tick of damage", t("NEW")))
    W(li("Radius decreased from 400/475/550/625 to 350/400/450/500", b([400, 475, 550, 625], [350, 400, 450, 500])))
    W(ul_close())
    W(ability("Unstable Concoction", slug="alchemist_unstable_concoction"))
    W(ul_open())
    W(li("Now applies 1 Corrosive Weaponry stack per second of brew time", t("NEW")))
    W(ul_close())
    W(ability("Corrosive Weaponry", slug="alchemist_corrosive_weaponry"))
    W(ul_open())
    W(li("Stacks per attack increased from 1 to 2", b(1, 2)))
    W(li("Max Stacks increased from 4/6/8/10 to 10/12/14/16", b([4, 6, 8, 10], [10, 12, 14, 16])))
    W(li("Movement Slow per stack decreased from 4/5/6/7% to 1.5/2/2.5/3%", b([4, 5, 6, 7], [1.5, 2, 2.5, 3])))
    W(li("Base Attack Damage Reduction per stack decreased from 3/4/5/6% to 1.5/2/2.5/3%", b([3, 4, 5, 6], [1.5, 2, 2.5, 3])))
    W(li("Stacks are also applied when enemies take damage from Alchemist's spells. Acid Spray applies 1 stack per second. Unstable Concoction applies 1 stack per second of brew time", t("NEW")))
    W(ul_close())
    W(ability("Chemical Rage", slug="alchemist_chemical_rage"))
    W(ul_open())
    W(li("Bonus Move Speed decreased from 30/45/60 to 20/30/40", b([30, 45, 60], [20, 30, 40])))
    W(ul_close())

    # Ancient Apparition
    W(hero_header("Ancient Apparition"))
    W(ability("Cold Feet", slug="ancient_apparition_cold_feet"))
    W(ul_open())
    W(li("Stun Duration rescaled from 1.9/2.2/2.5/2.8s to 1.8/2.2/2.6/3s", b([1.9, 2.2, 2.5, 2.8], [1.8, 2.2, 2.6, 3])))
    W(li("Break Distance is no longer affected by AoE bonuses", t("DEL")))
    W(ul_close())
    W(ability("Chilling Touch", slug="ancient_apparition_chilling_touch"))
    W(ul_open())
    W(li("Attack Range Bonus rescaled from 60/120/180/240 to 80/120/160/200", b([60, 120, 180, 240], [80, 120, 160, 200])))
    W(li("Death Rime Stacks increased from 1 to 2", b(1, 2)))
    W(li("Death Rime duration decreased from 4s to 3s", b(4, 3)))
    W(li("Aghanim's Scepter Mana Cost reduction decreased from 50% to 40%", b(50, 40)))
    W(ul_close())
    W(ability("Ice Blast", slug="ancient_apparition_ice_blast"))
    W(ul_open())
    W(li("Release sub-ability can now be cast while silenced", t("NEW")))
    W(li("Frostbitten heroes will now have a visual indicator on their overhead health bar showing where the shatter threshold is. The indicator is visible to everyone", t("QoL")))
    W(ul_close())

    # Anti-Mage
    W(hero_header("Anti-Mage"))
    W(facet_change("antimage_magebanes_mirror",
        old_desc=["Counterspell reflects spells back at their caster when activated. Reflected spells have 40% Spell Amplification", "Ally: Reflects spells when activated, with the same 40% Spell Amplification"],
        new_desc=["Burns 150/190/230/270% of the countered ability's mana cost from its caster and deals damage equal to 100% of the burned mana, up to 400 damage per reflected spell",
                  "Ally: Burns 270% of the countered ability's mana cost from its caster and deals damage equal to 100% of the burned mana, up to 400 damage per reflected spell",
                  "Spell reflection is no longer exclusive to this facet: Counterspell now reflects spells by default"],
        old_ability="antimage_counterspell",
        new_ability="antimage_counterspell"))
    W(ability("Counterspell", slug="antimage_counterspell"))
    W(ul_open())
    W(li("Now reflects spells by default, also when cast on an ally (Counterspell Ally)", t("NEW")))
    W(li("Passive Magic Resistance rescaled from 15/25/35/45% to 16/24/32/40%", b([15, 25, 35, 45], [16, 24, 32, 40])))
    W(ul_close())

    # Arc Warden
    W(hero_header("Arc Warden"))
    W(ul_open())
    W(hero_stat_card())
    W(li(attr_change("Agility", "Universal"), t("REWORK")))
    W(li("Base Damage decreased by 10", bstat_h("Arc Warden", "AttackDamageMin", "7.37e", -10), extra=note_box(hero="Arc Warden", field="AttackDamageMin", before_patch="7.37e")))
    W(li("Damage at level 1 decreased by 2 (from 53-59 to 51-57)", br(53, 59, 51, 57)))
    W(li("Damage gain per level increased from +3.0 to +3.6", b(3, 3.6)))
    W(li("Damage at level 30 increased by 21 (from 154-160 to 175-181)", br(154, 160, 175, 181)))
    W(li("Zet has attuned to the New Frontiers and no longer has 'Tempest' versions of abilities", t("DEL")))
    W(ul_close())
    W(facet_group("arc_warden_order", "arc_warden_disorder"))
    W(ul_open())
    W(li("Removed", t("DEL")))
    W(ul_close())
    W(new_facet("arc_warden_runed_replica", desc=[
        "Tempest Double: Tempest Double is infused with the bonuses of Power Runes for 10s when created",
        "Tempest Double: Level 1 - Invisibility Rune",
        "Tempest Double: Level 2 - Invisibility and Arcane Runes",
        "Tempest Double: Level 3 - Invisibility, Arcane and Haste Runes",
    ]))
    W(new_facet("arc_warden_power_capture", desc=[
        "Runic Infusion: Arc Warden gains +1.5 All Attributes permanently upon activating any Power Rune" + " " + inline_note("Automatic Regeneration Rune effect from Arc Warden's Innate ability doesn't count"),
        # the numbers as a table, the game's labels (owner 2026-11-06: "Magnetic Field внутри без таблицы - сделай")
        "Magnetic Field: Once created, the field pulls all runes in its radius towards it with increasing speed. Any rune that's within Magnetic Field or is pulled into it is automatically activated. Rune pull radius: 1200/1800/2400/3000. Rune pull force: 150" + " " + inline_note("Rune radius and speed values guarantee runes will always reach the field within the duration"),
    ]))
    # descriptions: the game's tooltips of 7.37e and 7.38; numbers: Valve's note, match the files of both patches
    W(two_selves_change("Flux", "arc_warden_flux",
        old_desc="Infuses a lone enemy unit with swirling, volatile energy, dealing damage over time and slowing the target. The damage is not applied if another enemy unit is near the target.",
        columns=("Damage per second", "Movement speed slow"),  # the game's labels (generator, owner 2026-11-06)
        hero=("15/30/45/60", "15/22/30/39%"),
        double=("20/45/70/95", "5/8/11/14%"),
        new_desc="Infuses a lone enemy unit with swirling, volatile energy, dealing damage over time and slowing the target. The damage is not applied if another enemy unit is near the target.",
        both=("15/30/45/60", "14/21/28/35%")))
    W(ul_open())
    W(li("Aghanim's Scepter: Silences when the target is alone. Increases damage by 50% and duration by 2s", t("NEW")))
    W(ul_close())
    W(two_selves_change("Magnetic Field", "arc_warden_magnetic_field",
        old_desc="Arc Warden generates a circular distortion field of magnetic energy around themself.",
        hero="100% evasion, 30/60/90/120 bonus attack speed",
        double="150 bonus attack range, 20/40/60/80 base attack damage",
        new_desc="Arc Warden generates a circular distortion field of magnetic energy. The magnetic field grants bonus attack speed and protects allied units within it by evading attacks coming from outside the field.",
        both="100% evasion, 30/60/90/120 bonus attack speed",
        rows_first=lambda: [
            li("No longer upgraded with Aghanim's Shard", t("DEL")),
            li("Now is a Point Targeted ability with 900 cast range. Can be double tapped for self-cast to create the field centered on the caster", t("REWORK")),
        ]))
    W(two_selves_change("Spark Wraith", "arc_warden_spark_wraith",
        old_desc="Summons a Spark Wraith that slowly materializes and patrols a targeted area until an enemy comes within its range. Once a target has been found the wraith fuses with them, dealing magical damage and slowing the unit. Non-hero units receive 40% more damage.",
        columns=("Activation delay", "Speed", "Slow duration", "Damage"),  # the game's labels, Valve's order
        hero=("2s", "400", "0.6/0.8/1/1.2s", "100/180/260/340"),
        double=("1s", "725", "0.4/0.5/0.6/0.7s", "75/140/205/270"),
        new_desc="Summons a Spark Wraith that slowly materializes and patrols a targeted area until an enemy comes within its range. Once a target has been found the wraith fuses with them, dealing magical damage and slowing the unit.",
        both=("1.5s", "550", "0.5/0.6/0.7/0.8s", "100/170/240/310"),
        rows_first=lambda: [
            li("No longer upgraded with Aghanim's Scepter", t("DEL")),
            li("No longer does 40% more damage to non-hero units", t("DEL")),
        ]))
    W(ul_open())
    W(li("Aghanim's Shard: When Spark Wraith activates, a secondary Spark Wraith will fuse with the next closest target that deals 80% damage. Increases Spark Wraith search radius by 100", t("NEW")))
    W(ul_close())
    # the old -> new card from the game files (owner 2026-11-05: "Tempest Double по сути rework получил"), as Demonic Cleanse;
    # the new penalty stands in the card's text, so its row stays hidden for the weights and the tag filters
    _td_old, _td_new = game_ability_pair("arc_warden_tempest_double", "7.38")
    W(ability_change(
        old=dict(name="Tempest Double", slug="arc_warden_tempest_double", desc=_td_old),
        new=dict(name="Tempest Double", slug="arc_warden_tempest_double", desc=_td_new),
        summary="Ability reworked",
        tag="rework",
        rows_first=lambda: [
            li("Now spawns with Arc Warden's current health and mana", t("NEW")),
            li("Cooldown decreased from 100/90/80s to 60/55/50s", b([100, 90, 80], [60, 55, 50], l=True)),
            li("Duration decreased from 60s to 18/21/24s", b(60, [18, 21, 24])),
            li("Tempest Double no longer has penalties when more than 2000 range away from Arc Warden", t("BUFF")),
            li("No longer restarts the ability cooldown if the Tempest Double is killed by enemies", t("BUFF")),
            li("Loses its sense of self and fractures over time, becoming slower and less accurate. Max Miss Chance: 35%. Max Self Slow: 35%", t("NERF"), covered=True),
        ],
    ))
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 15 Talent +2s Flux Duration replaced with +20% Flux Slow", t("SWAP")))
    W(li("Level 25 Talent Flux silences when target is alone replaced with -1s Spark Wraith Activation Delay", t("SWAP")))
    W(li("Level 15 Talent Magnetic Field Attack Speed increased from +16 to +25", b(16, 25)))
    W(ul_close())

    # Axe
    W(hero_header("Axe"))
    W(ul_open())
    W(li("Base damage increased by 1", bstat_h("Axe", "AttackDamageMin", "7.37e", 1), extra=note_box(hero="Axe", field="AttackDamageMin", before_patch="7.37e") + inline_note("Damage at level 1 increased from 55-59 to 56-60")))
    W(ul_close())
    W(ability("Battle Hunger", slug="axe_battle_hunger"))
    W(ul_open())
    W(li("Damage per second increased from 10/15/20/25 to 12/18/24/30", b([10, 15, 20, 25], [12, 18, 24, 30])))
    W(ul_close())
    W(ability("Counter Helix", slug="axe_counter_helix"))
    W(ul_open())
    W(li("Damage rescaled from 95/120/145/170 to 100/120/140/160", b([95, 120, 145, 170], [100, 120, 140, 160])))
    W(li("Aghanim's Scepter Attack Damage Reduction decreased from 20% to 15%", b(20, 15)))
    W(ul_close())
    W(ability("Culling Blade", slug="axe_culling_blade"))
    W(ul_open())
    W(li("Cooldown decreased from 100/85/70s to 80/75/70s", b([100, 85, 70], [80, 75, 70], l=True)))
    W(ul_close())

    # Bane
    W(hero_header("Bane"))
    W(ul_open())
    W(hero_stat_card())
    W(li("Base Damage increased by 25", bstat_h("Bane", "AttackDamageMin", "7.37e", 25), extra=note_box(hero="Bane", field="AttackDamageMin", before_patch="7.37e")))
    W(li("Damage at level 1 increased by 8 (from 47-53 to 55-61)", br(47, 53, 55, 61)))
    W(li("Damage gain per level decreased from +5.7 to +3.6", b(5.7, 3.6)))
    W(li("Damage at level 30 decreased by 61 (from 240-246 to 179-185)", br(240, 246, 179, 185)))
    W(ul_close())
    W(facet_header("bane_dream_stalker"))
    W(ul_open())
    W(li("Nightmare: Attack Speed Bonus increased from 40/50/60/70 to 40/60/80/100", b([40, 50, 60, 70], [40, 60, 80, 100])))
    W(ul_close())
    W(facet_header("bane_sleepwalk"))
    W(ul_open())
    W(li("Nightmare: Walk Speed increased from 85 to 110", b(85, 110)))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 10 Talent -3s Brain Sap Cooldown replaced with +125 Brain Sap Cast Range", t("SWAP")))
    W(ul_close())

    # Batrider
    W(hero_header("Batrider"))
    W(ul_open())
    W(hero_stat_card())
    W(li("Base Damage increased by 16", bstat_h("Batrider", "AttackDamageMin", "7.37e", 16), extra=note_box(hero="Batrider", field="AttackDamageMin", before_patch="7.37e")))
    W(li("Base Strength decreased from 25 to 23", b(25, 23)))
    W(li("Strength gain increased from 2.6 to 2.9", b(2.6, 2.9)))
    W(li("Agility gain increased from 1.4 to 1.8", b(1.4, 1.8)))
    W(li("Intelligence gain increased from 2.0 to 2.9", b(2, 2.9)))
    W(li("Damage gain per level decreased from +4.2 to +3.4", b(4.2, 3.4)))
    W(li("Damage at level 30 decreased by 34 (from 190-194 to 156-160)", br(190, 194, 156, 160)))
    W(li("Damage at level 1 unchanged (39-43)", t("MISC")))
    W(ul_close())
    W(facet_header("batrider_arsonist"))
    W(ul_open())
    W(li("Sticky Napalm: Building Damage increased from 35% to 45%", b(35, 45)))
    W(ul_close())
    W(ability("Flamebreak", slug="batrider_flamebreak"))
    W(ul_open())
    W(li("Movement Slow rescaled from 15/20/25/30% to 8/16/24/32%", b([15, 20, 25, 30], [8, 16, 24, 32])))
    W(ul_close())

    # Beastmaster
    W(hero_header("Beastmaster"))
    W(ul_open())
    W(hero_stat_card())
    W(li("Base Damage increased by 23", bstat_h("Beastmaster", "AttackDamageMin", "7.37e", 23), extra=note_box(hero="Beastmaster", field="AttackDamageMin", before_patch="7.37e")))
    W(li("Damage at level 1 increased by 7 (from 49-53 to 56-60)", br(49, 53, 56, 60)))
    W(li("Agility gain increased from 1.6 to 1.9", b(1.6, 1.9)))
    W(li("Intelligence gain increased from 1.2 to 1.9", b(1.2, 1.9)))
    W(li("Damage gain per level decreased from +4 to +3", b(4, 3)))
    W(li("Damage at level 30 decreased by 32 (from 194-198 to 162-166)", br(194, 198, 162, 166)))
    W(ul_close())
    W(ability("Call of the Wild Hawk", slug="beastmaster_call_of_the_wild_hawk", innate=False))
    W(ul_open())
    W(li("Dive Damage decreased from 60/90/120/150 to 50/80/110/140", b([60, 90, 120, 150], [50, 80, 110, 140])))
    W(li("Aghanim's Shard no longer decreases cooldown by 10s", t("DEL")))
    W(li("Aghanim's Shard now increases Summon Duration by 5s (from 25s to 30s)", t("NEW")))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 10 Talent +8% Inner Beast Magic Resist replaced with -5s Call Of The Wild Cooldown", t("SWAP"), extra=inline_note("Affects both Boar and Hawk abilities")))
    W(ul_close())

    # Bloodseeker
    W(hero_header("Bloodseeker"))
    W(facet_header("bloodseeker_bloodrush"))
    W(ul_open())
    W(li("Thirst: Active Bonus Move Speed increased from 4/8/12/16% to 6/12/18/24%", b([4, 8, 12, 16], [6, 12, 18, 24])))
    W(li("Thirst: Bonus Move Speed while on cooldown increased from 0% to 50%", b(0, 50)))
    W(li("Thirst: While active, now also doubles the healing from Sanguivore", t("NEW")))
    W(ul_close())
    W(ability("Sanguivore", slug="bloodseeker_sanguivore"))
    W(ul_open())
    W(li("Aghanim's Shard: Passively turns all Bloodseeker's overheal from his own abilities into an all damage barrier up to 50% of Bloodseeker's max health. Barrier amount decays by 1.5% per second", t("NEW")))
    # [patchnotes: belongs to bloodseeker_bloodrage]
    W(li("Aghanim's Scepter: Bloodseeker gains 30% lifesteal from all Pure damage dealt", t("NEW")))
    W(ul_close())
    W(ability("Blood Mist", slug="bloodseeker_blood_mist"))
    W(ul_open())
    W(li("Removed", t("DEL")))
    W(ul_close())
    W(ability("Bloodrage", slug="bloodseeker_bloodrage"))
    W(ul_open())
    W(li("Aghanim's Scepter: Attacks under effect of Bloodrage deal 3% of the target's max health as pure damage", t("NEW")))
    W(li("No longer upgraded with Aghanim's Shard", t("DEL")))
    W(ul_close())
    W(ability("Blood Rite", slug="bloodseeker_blood_bath"))
    W(ul_open())
    W(li("Damage type changed from Magical to Pure", t("REWORK")))
    W(li("Damage decreased from 115/190/265/340 to 90/145/200/255", b([115, 190, 265, 340], [90, 145, 200, 255])))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 20 Talent +15% Spell Lifesteal replaced with -0.7% Bloodrage Max Health Damage Per Second", t("SWAP")))
    W(li("Level 10 Talent Blood Rite Damage decreased from +135 to +100", b(135, 100)))
    W(ul_close())

    # Bounty Hunter
    W(hero_header("Bounty Hunter"))
    W(facet_header("bounty_hunter_mugging"))
    W(ul_open())
    W(li("Gold Steal increased from 4/8/12/16 to 4/11/18/25", b([4, 8, 12, 16], [4, 11, 18, 25])))
    W(ul_close())
    W(ability("Track", slug="bounty_hunter_track"))
    W(ul_open())
    W(li("Damage Amplification rescaled from 6/12/18% to 8/12/16%", b([6, 12, 18], [8, 12, 16])))
    W(li("Self Bonus Speed decreased from 16/20/24% to 12/16/20%", b([16, 20, 24], [12, 16, 20])))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 10 Talent +30 Jinada Damage replaced with +20 Damage", t("SWAP")))
    W(li("Level 15 Talent Track Gold increased from +45 to +50", b(45, 50)))
    W(ul_close())

    # Brewmaster
    W(hero_header("Brewmaster"))
    W(ul_open())
    W(hero_stat_card())
    W(li("Base Damage increased by 17", bstat_h("Brewmaster", "AttackDamageMin", "7.37e", 17), extra=note_box(hero="Brewmaster", field="AttackDamageMin", before_patch="7.37e")))
    W(li("Damage at level 1 increased by 2 (from 50-57 to 52-59)", br(50, 57, 52, 59)))
    W(li("Damage gain per level decreased from +5.1 to +3.3", b(5.1, 3.3)))
    W(li("Damage at level 30 decreased by 61 (from 227-234 to 166-173)", br(227, 234, 166, 173)))
    W(ul_close())
    W(facet_header("brewmaster_roll_out_the_barrel"))
    W(ul_open())
    W(li("Cinder Brew: Barrel Speed increased from 900 to 950", b(900, 950)))
    W(li("Cinder Brew: Barrel Impact Damage increased from 40/60/80/100 to 40/70/100/130", b([40, 60, 80, 100], [40, 70, 100, 130])))
    W(ul_close())
    W(ability("Belligerent", slug="brewmaster_belligerent", innate=True))
    W(ul_open())
    W(li("Bonus Attack Damage increased from 20% to 25%", b(20, 25)))
    W(ul_close())
    W(ability("Drunken Brawler", slug="brewmaster_drunken_brawler"))
    W(ability("Storm Brawler", slug="brewmaster_drunken_brawler_storm"))
    W(ul_open())
    W(li("Bonus Move Speed decreased from 5/7/9/11% to 4/6/8/10%", b([5, 7, 9, 11], [4, 6, 8, 10])))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 20 Talent Attack Speed increased from +90 to +100", b(90, 100)))
    W(ul_close())

    # Bristleback
    W(hero_header("Bristleback"))
    W(facet_header("bristleback_berserk"))
    W(ul_open())
    W(li("Removed", t("DEL")))
    W(ul_close())
    W(facet_header("bristleback_seeing_red"))
    W(ul_open())
    W(li("Warpath: Bristleback now shares his vision with his team, but still does not receive his team's vision", t("BUFF")))
    W(ul_close())
    W(ability("Bristleback", slug="bristleback_bristleback"))
    W(ul_open())
    W(li("Aghanim's Scepter Mana Cost increased from 100 to 125", b(100, 125, l=True)))
    W(li("Quill Sprays that were released by the ability now deal damage that is classified as reflection damage", t("REWORK")))
    W(ul_close())
    W(ability("Warpath", slug="bristleback_warpath"))
    W(ul_open())
    W(li("Movement Speed Per Stack decreased from 2/3/4% to 2/2.5/3%", b([2, 3, 4], [2, 2.5, 3])))
    W(ul_close())
    W(ability("Hairball", slug="bristleback_hairball"))
    W(ul_open())
    W(li("Mana Cost increased from 40 to 60", b(40, 60, l=True)))
    W(ul_close())

    # Broodmother
    W(hero_header("Broodmother"))
    W(ul_open())
    W(hero_stat_card())
    W(li(attr_change("Universal", "Agility"), t("REWORK")))
    W(li("Base Damage increased by 20", bstat_h("Broodmother", "AttackDamageMin", "7.37e", 20), extra=note_box(hero="Broodmother", field="AttackDamageMin", before_patch="7.37e")))
    W(li("Base Strength decreased from 19 to 18", b(19, 18)))
    W(li("Strength gain increased from 2.3 to 2.9", b(2.3, 2.9)))
    W(li("Agility gain increased from 2.6 to 3.4", b(2.6, 3.4)))
    W(li("Intelligence gain increased from 1.4 to 2.0", b(1.4, 2)))
    W(li("Damage gain per level decreased from +4.4 to +3.4", b(4.4, 3.4)))
    W(li("Damage at level 30 decreased by 45 (from 204-210 to 159-165)", br(204, 210, 159, 165)))
    W(li("Damage at level 1 unchanged (47-53)", t("MISC")))
    W(ul_close())
    W(facet_header("broodmother_necrotic_webs"))
    W(ul_open())
    W(li("Spin Web: Enemy Regen Reduction rescaled from 15/20/25/30% to 10/30/50/70%", b([15, 20, 25, 30], [10, 30, 50, 70])))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 10 Talent +2 Spin Web Max Webs replaced with +0.5% Spider's Milk Hero Health As Heal", t("SWAP")))
    W(li("Level 25 Talent BAT Reduction during Insatiable Hunger decreased from 0.3s to 0.25s", b(0.3, 0.25)))
    W(ul_close())

    # Centaur Warrunner
    W(hero_header("Centaur Warrunner"))
    W(facet_header("centaur_counter_strike"))
    W(ul_open())
    W(li("Double Edge: Damage taken as damage bonus increased from 25% to 35%", b(25, 35)))
    W(ul_close())
    W(ability("Retaliate", slug="centaur_return"))
    W(ul_open())
    W(li("Damage done is now classified as reflection damage", t("REWORK")))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 10 Talent Movement Speed decreased from +20 to +15", b(20, 15)))
    W(ul_close())

    # Chaos Knight
    W(hero_header("Chaos Knight"))
    W(ul_open())
    W(li("Agility gain increased from 1.4 to 1.8", b(1.4, 1.8)))
    W(ul_close())
    W(facet_header("chaos_knight_strong_illusions"))
    W(ul_open())
    W(li("Removed", t("DEL")))
    W(ul_close())
    W(new_facet("chaos_knight_facet_fundamental_forging", desc=[
        "When Chaos Knight crafts a neutral item, 2 of his Artifact choices will be for the current tier and 2 of his choices will be for the next tier (if possible). He does not get the option to keep his current Artifact between tiers",
    ]))
    W(new_facet("chaos_knight_cloven_chaos", desc=[
        "Chaos Bolt: Chaos Bolt splits in half upon striking its target, stunning one additional enemy and damaging another. Prioritizes heroes. Bounce range is 60% of the ability's cast range. Additional targets do not create Shard illusions" + " " + inline_note("Always stuns when splitting to a single target"),
    ]))
    W(ability("Chaos Bolt", slug="chaos_knight_chaos_bolt"))
    W(ul_open())
    W(li("Cast range increased from 500 to 600", b(500, 600)))
    W(ul_close())
    W(ability("Chaos Strike", slug="chaos_knight_chaos_strike"))
    W(ul_open())
    W(li("Now follows global Lifesteal rules (as a result, creep penalty improved from 70% to 40%)", b(70, 40, l=True)))
    W(li("Critical Minimum decreased from 125% to 120%", b(125, 120)))
    W(li("Critical Maximum increased from 140/175/210/245% to 140/180/220/260%", b([140, 175, 210, 245], [140, 180, 220, 260])))
    W(li("No longer deals bonus damage to creeps", t("DEL")))
    W(ul_close())

    # Chen
    W(hero_header("Chen"))
    W(ul_open())
    W(hero_stat_card())
    W(li(attr_change("Universal", "Intelligence"), t("REWORK")))
    W(li("Damage at level 1 rescaled from 48-55 to 46-56", br(48, 55, 46, 56)))
    W(li("Base Damage increased by 18-21", bstat_h("Chen", "AttackDamageMin", "7.37e", 18), extra=note_box(hero="Chen", field="AttackDamageMin", before_patch="7.37e", extra_note="Damage spread increased from 7 to 10")))
    W(li("Damage gain per level decreased from +5.1 to +3.2", b(5.1, 3.2)))
    W(li("Damage at level 30 decreased from 226-233 to 152-162", br(226, 233, 152, 162)))
    W(ul_close())
    W(facet_header("chen_wolf_convert"))
    W(ul_open())
    W(li("Removed", t("DEL")))
    W(ul_close())
    W(new_facet("chen_frog_convert", desc=[
        "Chen's convert is an amphibian creep. Summoned unit depends on the level of Holy Persuasion: Marshmage Apprentice (levels 0 and 1) or Marshmage (levels 2-4)",
    ]))
    W(ability("Divine Favor", slug="chen_divine_favor"))
    W(ul_open())
    W(li("No longer upgraded with Aghanim's Scepter", t("DEL")))
    W(ul_close())
    W(ability("Holy Persuasion", slug="chen_holy_persuasion"))
    W(ul_open())
    W(li("Aghanim's Scepter's Martyrdom healing changed from current level of Hand of God to instant heal equal to 30% of the Martyr's current health", t("REWORK")))
    W(li("Aghanim's Scepter's Martyrdom Cooldown decreased from 8s to 4s", b(8, 4, l=True)))
    W(li("Aghanim's Scepter's Martyrdom Cast Range decreased from Global to 1200", t("NERF")))
    W(li("Aghanim's Scepter's Martyrdom can no longer be cast on enemies to damage them", t("DEL")))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 10 Talent -2s Divine Favor Teleport Delay replaced with +150 Convert Attack Speed", t("SWAP")))
    W(li("Level 25 Talent +200/+10 Hand of God Heal/Heal Over Time replaced with Hand of God Fully Heals Chen and His Creeps", t("SWAP"), extra=inline_note("Healing over time is still applied")))
    W(ul_close())

    # Clinkz
    W(hero_header("Clinkz"))
    W(facet_header("clinkz_suppressive_fire"))
    W(ul_open())
    W(li("Strafe: Miss chance debuff duration rescaled to 2s and is no longer dependent on Strafe's remaining duration", t("REWORK"), extra=inline_note("Duration is refreshed with each attack under the Strafe effect")))
    W(li("Strafe: Miss Chance per stack increased from 5% to 30%", b(5, 30)))
    W(li("Strafe: No longer increases attack range bonus by 100", t("DEL")))
    W(ul_close())
    W(facet_header("clinkz_engulfing_step"))
    W(ul_open())
    W(li("Death Pact: Now can be cast while rooted or leashed, but without teleporting Clinkz to the target location", t("NEW")))
    W(li("Death Pact: Added alt-cast mode which disables teleportation", t("QoL")))
    W(ul_close())
    W(ability("Tar Bomb", slug="clinkz_tar_bomb"))
    W(ul_open())
    W(li("Can now be put on autocast so Clinkz will throw a tar bomb when attacking, if the ability is available", t("QoL")))
    W(ul_close())
    W(ability("Death Pact", slug="clinkz_death_pact"))
    W(ul_open())
    W(li("Fixed Clinkz not gaining a Death Pact charge if he has 2 available charges until he casts it at least once", t("MISC")))
    W(ul_close())
    W(ability("Skeleton Walk", slug="clinkz_wind_walk"))
    W(ul_open())
    W(li("Bonus Movement Speed decreased from 25/40/55% to 25/35/45%", b([25, 40, 55], [25, 35, 45])))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 10 Talent +15 Tar Bomb Bonus Damage replaced with +0.75s Strafe Duration", t("SWAP")))
    W(ul_close())

    # Clockwerk
    W(hero_header("Clockwerk"))
    W(ul_open())
    W(hero_stat_card())
    W(li(attr_change("Universal", "Strength"), t("REWORK")))
    W(li("Base Damage increased by 16", bstat_h("Clockwerk", "AttackDamageMin", "7.37e", 16), extra=note_box(hero="Clockwerk", field="AttackDamageMin", before_patch="7.37e")))
    W(li("Base Strength decreased from 27 to 26", b(27, 26)))
    W(li("Damage at level 1 increased by 2 (from 48-50 to 50-52)", br(48, 50, 50, 52)))
    W(li("Strength gain increased from 3.1 to 3.2", b(3.1, 3.2)))
    W(li("Agility gain increased from 2.1 to 2.3", b(2.1, 2.3)))
    W(li("Damage gain per level decreased from +4.8 to +3.2", b(4.8, 3.2)))
    W(li("Damage at level 30 decreased by 62 (from 218-220 to 156-158)", br(218, 220, 156, 158)))
    W(ul_close())
    W(facet_header("rattletrap_hookup"))
    W(ul_open())
    W(li("Hookshot: Now requires at least one other allied hero to be within a 350 radius of the Hookshot target", t("NEW")))
    W(li("Hookshot: No longer requires to hook an allied target", t("BUFF")))
    W(ul_close())
    W(ability("Battery Assault", slug="rattletrap_battery_assault"))
    W(ul_open())
    W(li("No longer deals bonus damage against creeps", t("DEL")))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 10 Talent -2s Rocket Flare Cooldown replaced with +0.4s Rocket Flare Slow Duration", t("SWAP")))
    W(ul_close())

    # Crystal Maiden
    W(hero_header("Crystal Maiden"))
    W(facet_group("crystal_maiden_frozen_expanse", "crystal_maiden_cold_comfort"))
    W(ul_open())
    W(li("Removed", t("DEL")))
    W(ul_close())
    W(new_facet("crystal_maiden_arcane_overflow", desc=[
        "Arcane Aura: Arcane Aura can be activated to temporarily provide Crystal Maiden with 35% Spell Amplification, but increasing Mana Costs of her abilities by 50%. While active, any time Crystal Maiden uses her other abilities, allied heroes within 1200 radius receive 25% of the mana spent. Duration: 10s. No Mana Cost. Cooldown: 30s",
        "Arcane Aura: The ability duration is paused during the Freezing Field. Can't be cast during the Ultimate with Aghanim's Scepter, but still has full effect",
    ]))
    W(new_facet("crystal_maiden_glacial_guard", desc=[
        "Crystal Nova: Increases radius by 100 and grants allied heroes in the affected area a 40/70/100/130 physical barrier for 4s. Crystal Maiden receives double the barrier",
    ]))
    W(ability("Blueheart Floe", slug="crystal_maiden_blueheart_floe", innate=True))
    W(ul_open())
    W(li("Now levels up with Freezing Field", t("REWORK")))
    W(li("Mana Regen Amplification rescaled from 50% to 25/50/75/100%", b(50, [25, 50, 75, 100])))
    W(ul_close())
    W(ability("Crystal Nova", slug="crystal_maiden_crystal_nova"))
    W(ul_open())
    W(li("Slow Duration decreased from 5s to 4s", b(5, 4)))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 10 Talent +100 Crystal Nova AoE replaced with +12 Intelligence", t("SWAP")))
    W(ul_close())

    # Dark Seer
    W(hero_header("Dark Seer"))
    W(ul_open())
    W(hero_stat_card())
    W(li(attr_change("Universal", "Intelligence"), t("REWORK")))
    W(li("Base Damage increased by 26", bstat_h("Dark Seer", "AttackDamageMin", "7.37e", 26), extra=note_box(hero="Dark Seer", field="AttackDamageMin", before_patch="7.37e")))
    W(li("Damage at level 1 increased by 5 (from 49-55 to 54-60)", br(49, 55, 54, 60)))
    W(li("Damage gain per level decreased from +5 to +2.7", b(5, 2.7)))
    W(li("Damage at level 30 decreased by 75 (from 221-227 to 146-152)", br(221, 227, 146, 152)))
    W(ul_close())
    W(facet_header("dark_seer_atkspd"))
    W(ul_open())
    W(li("Quick Wit: Attack Speed per Intelligence increased from 0.5 to 1", b(0.5, 1)))
    W(ul_close())
    W(ability_change(
        old=dict(
            name="Mental Fortitude", slug="dark_seer_mental_fortitude", innate=True,
            desc=[
                "Passive.",
                "Dark Seer's Intelligence cannot be lower than the average of his Strength and Agility.",
                "If the average between his Strength and Agility is higher, he gains Bonus Intelligence to match them.",
            ],
        ),
        new=dict(
            name="Aggrandize", slug="dark_seer_aggrandize", innate=True,
            desc=[
                "Passive, improves with Dark Seer's level.",
                "When Dark Seer levels up, he restores a percentage of his max health and mana. Restore percentage is equal to <b>10% + 2%</b> per hero level. Disabled by Break.",
            ],
        ),
        summary="New innate ability.",
        tag="new",
    ))

    # Dark Willow
    W(hero_header("Dark Willow"))
    W(ul_open())
    W(hero_stat_card())
    W(li(attr_change("Universal", "Intelligence"), t("REWORK")))
    W(li("Base Damage increased by 22", bstat_h("Dark Willow", "AttackDamageMin", "7.37e", 22), extra=note_box(hero="Dark Willow", field="AttackDamageMin", before_patch="7.37e")))
    W(li("Damage at level 1 increased by 2 (from 46-54 to 48-56)", br(46, 54, 48, 56)))
    W(li("Agility gain increased from 1.3 to 1.6", b(1.3, 1.6)))
    W(li("Intelligence gain increased from 2.6 to 3.5", b(2.6, 3.5)))
    W(li("Damage gain per level decreased from +4.1 to +3.5", b(4.1, 3.5)))
    W(li("Damage at level 30 decreased by 32 (from 195-203 to 163-171)", br(195, 203, 163, 171)))
    W(ul_close())
    W(facet_header("dark_willow_thorny_thicket"))
    W(ul_open())
    W(li("Removed", t("DEL")))
    W(ul_close())
    W(new_facet("dark_willow_shattering_crown", desc=[
        "Cursed Crown: While ticking, the effect accumulates 35% of any damage dealt to the target by Dark Willow, and 15% of attack damage dealt by allied heroes. When the counter ends, the accumulated damage is dealt to each enemy in the stun radius as magical damage" + " " + inline_note("Accumulates damage before reductions. Will not deal damage when dispelled"),
        "Cursed Crown: Aghanim's Shard allows the ability to deal accumulated damage when dispelled",
    ]))
    W(ability("Cursed Crown", slug="dark_willow_cursed_crown"))
    W(ul_open())
    W(li("Aghanim's Shard no longer reduces stun delay by 1s", t("DEL")))
    W(li("Aghanim's Shard now decreases cooldown by 1.5s", t("NEW")))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 10 Talent -2s Shadow Realm Cooldown replaced with +10 Intelligence", t("SWAP")))
    W(li("Level 10 Talent +0.5s Cursed Crown Stun Duration replaced with +1s Bedlam Duration", t("SWAP")))
    W(ul_close())

    # Dawnbreaker
    W(hero_header("Dawnbreaker"))
    W(facet_header("dawnbreaker_gleaming_hammer"))
    W(ul_open())
    W(li("Removed", t("DEL")))
    W(ul_close())
    W(new_facet("dawnbreaker_blaze", desc=[
        "Starbreaker: After the final smash, all allies within 700 radius gain 9/12/15/18 bonus attack speed per each Starbreaker's swipe or smash that hits an enemy hero. Dawnbreaker herself gains 15/21/27/33 attack speed. Buff Duration: 4s" + " " + inline_note("Effect is calculated per landed swipe, so hitting 2 heroes with 1 swipe will provide only 1 effect"),
    ]))
    W(new_facet("dawnbreaker_hearthfire", desc=[
        "Celestial Hammer: Dawnbreaker and her allied heroes gain 10/15/20/25% bonus movespeed when walking on hammer's fire trail and for 1s after leaving it",
    ]))
    W(ability("Starbreaker", slug="dawnbreaker_fire_wreath"))
    W(ul_open())
    W(li("Aghanim's Shard movement speed penalty increased from 25% to 35%", b(25, 35, l=True)))
    W(ul_close())
    W(ability("Solar Guardian", slug="dawnbreaker_solar_guardian"))
    W(ul_open())
    W(li("Aghanim's Scepter reworked: Solar Guardian’s Pulsing aura now lingers for 3s after landing and follows Dawnbreaker around. Also increases Solar Guardian's heal per pulse by 10/15/20, while reducing channel/air time from 1.7/0.8s to 1.0/0.5s", t("REWORK")))
    W(li("Bonus Heal per pulse decreased from 15/20/25 to 10/15/20 (total healing per pulse reduced from 60/90/120 to 55/85/115)", b([15, 20, 25], [10, 15, 20])))
    W(li("Bonus evasion, early landing sub-ability and movement mid flight are removed", t("DEL")))
    W(li("Compared to the previous Aghanim's Scepter: instead of Air Time being increased by 3.5s, now it's decreased by 0.3s. Total cast time decreased from 2.5s to 1.5s", b(2.5, 1.5, l=True)))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 10 Talent +20 Starbreaker Swipe/Smash Damage replaced with +12 Damage", t("SWAP")))
    W(li("Level 15 Talent Luminosity Critical Strike Damage decreased from +50% to +40%", b(50, 40)))
    W(li("Level 25 Talent Starbreaker Cooldown Reduction decreased from 5s to 4s", b(5, 4)))
    W(ul_close())

    # Dazzle
    W(hero_header("Dazzle"))
    W(ul_open())
    W(hero_stat_card())
    W(li("Base Damage increased by 16", bstat_h("Dazzle", "AttackDamageMin", "7.37e", 16), extra=note_box(hero="Dazzle", field="AttackDamageMin", before_patch="7.37e")))
    W(li("Strength gain increased from 2.0 to 2.3", b(2, 2.3)))
    W(li("Agility gain increased from 1.4 to 1.7", b(1.4, 1.7)))
    W(li("Intelligence gain increased from 2.8 to 3.7", b(2.8, 3.7)))
    W(li("Damage gain per level decreased from +4.3 to +3.5", b(4.3, 3.5)))
    W(li("Damage at level 30 decreased by 35 (from 201-207 to 166-172)", br(201, 207, 166, 172)))
    W(li("Damage at level 1 unchanged (47-53)", t("MISC")))
    W(ul_close())
    W(facet_header("dazzle_facet_nothl_boon"))
    W(ul_open())
    W(li("Weave: Now doubles the stacks applied to allies", t("NEW")))
    W(ul_close())
    W(facet_header("dazzle_poison_bloom"))
    W(ul_open())
    W(li("Weave: Now doubles the stacks applied to enemies", t("NEW")))
    W(ul_close())
    W(ability("Weave", slug="dazzle_innate_weave", innate=True))
    W(ul_open())
    W(li("Now levels with Nothl Projection", t("REWORK"), extra=inline_note("Dazzle's new Ultimate")))
    W(li("Armor Change per stack rescaled from 1 to 0.5/0.75/1/1.25", b(1, [0.5, 0.75, 1, 1.25])))
    W(ul_close())
    W(ability("Bad Juju", slug="dazzle_bad_juju"))
    W(ul_open())
    W(li("Removed", t("DEL")))
    W(ul_close())
    W(ability("Poison Touch", slug="dazzle_poison_touch"))
    W(ul_open())
    W(li("Cooldown decreased from 27/23/19/15s to 24/21/18/15s", b([27, 23, 19, 15], [24, 21, 18, 15], l=True)))
    W(li("No longer upgraded with Aghanim's Shard", t("DEL")))
    W(ul_close())
    W(ability("Shallow Grave", slug="dazzle_shallow_grave"))
    W(ul_open())
    W(li("Cooldown decreased from 36/30/24/18s to 30/26/22/18s", b([36, 30, 24, 18], [30, 26, 22, 18], l=True)))
    W(ul_close())
    W(ability("Shadow Wave", slug="dazzle_shadow_wave"))
    W(ul_open())
    W(li("Cooldown decreased from 12/11/10/9s to 10/9/8/7s", b([12, 11, 10, 9], [10, 9, 8, 7], l=True)))
    W(li("Aghanim's Scepter no longer allows to perform attacks if Dazzle is disarmed", t("DEL")))
    W(ul_close())
    # the game's own text and numbers (a table), as every new ability (owner 2026-11-06: "Nothl Projection плохо оформлен,
    # также дублирующее New Ultimate ability. строка"); the patch notes' facts the game text lacks stay as rows
    _np = game_ability_desc("dazzle_nothl_projection", "7.38",
                            note="Shallow Grave healing will trigger even if it was cast before Nothl Projection, but expired during it")
    W(ability_change(
        old=None,
        new=dict(
            name="Nothl Projection",
            slug="dazzle_nothl_projection",
            desc=_np + [
                "When Dazzle's spirit moves further than <b>1600</b> units from his body, it is tugged back towards the body with the intensity of this pull increasing the further Dazzle's soul travels.",
                "Dazzle can't attack buildings or use Hand of Midas while in Soul form.",
                aghs_shard_line("Allows to cast Nothl Projection while disabled and provides 20% Outgoing Healing Amplification for the duration."),
            ],
        ),
        summary="New ultimate ability.",
        tag="new",
    ))
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 20 Talent 200 Heal on Shallow Grave End replaced with -4s Shallow Grave Cooldown", t("SWAP")))
    W(ul_close())

    # Death Prophet
    W(hero_header("Death Prophet"))
    W(ul_open())
    W(hero_stat_card())
    W(li(attr_change("Intelligence", "Universal"), t("REWORK")))
    W(li("Base Damage decreased by 3", bstat_h("Death Prophet", "AttackDamageMin", "7.37e", -3), extra=note_box(hero="Death Prophet", field="AttackDamageMin", before_patch="7.37e")))
    W(li("Base Agility increased from 16 to 17", b(16, 17)))
    W(li("Damage gain per level increased from +3 to +3.6", b(3, 3.6)))
    W(li("Damage at level 30 increased by 21 (from 150-160 to 171-181)", br(150, 160, 171, 181)))
    W(li("Damage at level 1 unchanged (49-59)", t("MISC")))
    W(ul_close())
    W(facet_header("death_prophet_suppress"))
    W(ul_open())
    W(li("Removed", t("DEL")))
    W(ul_close())
    W(facet_header("death_prophet_ghosts"))
    W(ul_open())
    W(li("Exorcism: Hero Spirit Damage increased from 91/99/107 to 91/109/127", b([91, 99, 107], [91, 109, 127]), extra=inline_note("From 88-94/96-102/104-110 to 88-94/106-112/124-130")))
    W(li("Exorcism: If a hero dies during Exorcism, their spirit is now added to both the current Exorcism, and as a charge for the next one", t("NEW"), extra=inline_note("Killed heroes used to be added only to the ongoing Exorcism")))
    W(ul_close())
    W(ability("Witchcraft", slug="death_prophet_witchcraft"))
    W(ul_open())
    W(li_formula("Movement Speed per level decreased", "0.75% per level", "0.5% per level", lambda L: 0.75 * L, lambda L: 0.5 * L, value_fmt="{:g}%"))
    W(li_formula("Spell Cooldown Reduction per level increased", "0.5% per level", "0.75% per level", lambda L: 0.5 * L, lambda L: 0.75 * L, value_fmt="{:g}%"))
    W(ul_close())

    # Disruptor
    W(hero_header("Disruptor"))
    W(facet_header("disruptor_thunderstorm"))
    W(ul_open())
    W(li("Thunder Strike: Now procs its effect on units within the Kinetic Field even if the initial target is outside of it", t("BUFF")))
    W(ul_close())
    W(facet_header("disruptor_line_walls"))
    W(ul_open())
    W(li("Base Charge Restore Time decreased from 20/18/16/14s to 20/17/14/11s", b([20, 18, 16, 14], [20, 17, 14, 11], l=True)))
    W(li("Mana Cost decreased from 70 to 50", b(70, 50, l=True)))
    W(ul_close())
    W(ability("Thunder Strike", slug="disruptor_thunder_strike"))
    W(ul_open())
    W(li("Radius increased from 240 to 260", b(240, 260)))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 10 Talent -3s Kinetic Field Cooldown replaced with +20 Movement Speed", t("SWAP")))
    W(li("Level 10 Talent Thunder Strike Damage per Strike increased from +10 to +15", b(10, 15)))
    W(li("Level 20 Talent Thunder Strike Slow Duration increased from +0.5s to +0.6s", b(0.5, 0.6)))
    W(li("Level 20 Talent +2s Kinetic Fence Duration replaced with +1 Kinetic Fence Charge", t("SWAP"), facet="disruptor_line_walls"))
    W(ul_close())

    # Doom
    W(hero_header("Doom"))
    W(facet_header("doom_bringer_gluttony"))
    W(ul_open())
    W(li("Devour: Base Charge Restore Time decreased from 85s to 80s", b(85, 80, l=True)))
    W(ul_close())
    W(facet_header("doom_bringer_impending_doom"))
    W(ul_open())
    W(li("Doom: No longer decreases damage per second", t("BUFF")))
    W(ul_close())
    W(ability("Lvl ? Pain", slug="doom_bringer_lvl_pain"))
    W(ul_open())
    W(li("Bonus damage increased from 15% to 25%", b(15, 25)))
    W(ul_close())
    W(ability("Infernal Blade", slug="doom_bringer_infernal_blade"))
    W(ul_open())
    W(li("Base Burn Damage rescaled from 20/30/40/50 to 15/30/45/60", b([20, 30, 40, 50], [15, 30, 45, 60])))
    W(ul_close())
    W(ability("Doom", slug="doom_bringer_doom"))
    W(ul_open())
    W(li("Cast Range decreased from 500 to 400", b(500, 400)))
    W(li("Damage per second decreased from 30/50/70 to 25/45/65", b([30, 50, 70], [25, 45, 65])))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 10 Talent +10 Scorched Earth Damage replaced with +0.2s Infernal Blade Stun Duration", t("SWAP")))
    W(ul_close())

    # Dragon Knight
    W(hero_header("Dragon Knight"))
    W(facet_change("dragon_knight_fire_dragon",
        old_desc=["While in human form, attacks have 30/40/50/60% cleave with 400 range", "While in dragon form, cleave increases by another 20/30/40/50% and turns into splash damage to all enemies within 350 range from the attack target"],
        new_desc=["Dragon Tail: While in dragon form, Dragon Tail applies to enemies in a 175 radius around the target",
                  "Wyrm's Wrath: Attacks deal 10/20/30/40 bonus magic damage to enemies",
                  "Wyrm's Wrath: Increases all AoE effects by 25/50/75/100"]))
    W(facet_header("dragon_knight_corrosive_dragon"))
    W(ul_open())
    # Valve's "Now also makes all … abilities deal physical damage" and four rows per ability are one change (owner
    # 2026-11-07: "объедини их … с реворк тегом и 4 иконками способностей"; "сначала иконки способностей подряд")
    W(li(" ".join(mech_example("Dragon Knight's " + a) for a in (
        "Breathe Fire", "Dragon Tail", "Wyrm's Wrath", "Fireball")) + " Damage type changed to Physical", t("REWORK")))
    W(ul_close())
    W(ability("Elder Dragon Form", slug="dragon_knight_elder_dragon_form"))
    W(ul_open())
    W(li("Now improves effects of Wyrm's Wrath by 20/30/40/50% regardless of the chosen facet", t("NEW"), extra=inline_note("Doesn't affect durations of those effects")))
    W(li("Attack splash AoE decreased from 350 to 275", b(350, 275)))
    W(li("Bonus Move Speed decreased from 30/35/40/45 to 20/25/30/35", b([30, 35, 40, 45], [20, 25, 30, 35])))
    W(li("While in dragon form, attacks now apply 30/40/50/60% of the damage to targets in the attack splash AoE", t("REWORK")))
    W(ul_close())
    W(ability("Fireball", slug="dragon_knight_fireball"))
    W(ul_open())
    W(li("Radius decreased from 350 to 275", b(350, 275)))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 25 Talent +400 AoE Dragon Tail During Elder Dragon Form replaced with +50% Wyrm's Wrath effect during Elder Dragon Form", t("SWAP")))
    W(ul_close())

    # Drow Ranger
    W(hero_header("Drow Ranger"))
    W(ability("Vantage Point", slug="drow_ranger_vantage_point", innate=True))
    W(ul_open())
    W(li("Damage bonus from high ground increased from 20% to 30%", b(20, 30)))
    W(ul_close())
    W(ability("Precision Aura", slug="drow_ranger_trueshot"))
    W(ul_open())
    W(li("Now levels with Marksmanship", t("REWORK")))
    W(li_formula("Self Agility percentage bonus rescaled", "2% per hero level", "4/8/12/16% + 1% per level",
                 lambda L: 2 * L, lambda L: [4, 8, 12, 16][0 if L < 6 else min(3, (L - 6) // 6 + 1)] + 1 * L,
                 levels=[1, 5, 6, 11, 12, 17, 18, 25, 30], tag_levels=range(1, 31), label="Hero level", value_fmt="{:g}%",
                 inline_note_text="Allies still get 50% of the total bonus. Marksmanship taken at hero levels 6, 12 and 18"))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 10 Talent +15 Frost Arrow Bonus Damage replaced with +1 Multishot Arrow Per Wave", t("SWAP")))
    W(li("Level 10 Talent -3.5s Gust Cooldown replaced with Gust Costs No Mana", t("SWAP")))
    W(ul_close())

    # Earth Spirit
    W(hero_header("Earth Spirit"))
    W(facet_header("earth_spirit_ready_to_roll"))
    W(ul_open())
    W(li("Rolling Boulder: Bonus movespeed is also granted to Earth Spirit when rolling over an allied hero", t("NEW")))
    W(ul_close())
    W(ability("Boulder Smash", slug="earth_spirit_boulder_smash"))
    W(ul_open())
    W(li("No longer deals bonus damage to creeps", t("DEL")))
    W(ul_close())
    W(ability("Geomagnetic Grip", slug="earth_spirit_geomagnetic_grip"))
    W(ul_open())
    W(li("Damage increased from 50/125/200/275 to 70/140/210/280", b([50, 125, 200, 275], [70, 140, 210, 280])))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 10 Talent +8% Spell Amplification replaced with +150 Rolling Boulder Distance", t("SWAP")))
    W(li("Level 15 Talent +110 Rolling Boulder Damage replaced with +80 Boulder Smash Damage", t("SWAP")))
    W(li("Level 15 Talent +25% Magnetize Damage & Duration replaced with +0.3s Rolling Boulder Stun Duration", t("SWAP")))
    W(li("Level 20 Talent +250 Rolling Boulder Distance replaced with +160 Rolling Boulder Damage", t("SWAP")))
    W(li("Level 20 Talent +100 Boulder Smash Damage replaced with +30% Magnetize Damage & Duration", t("SWAP")))
    W(li("Level 25 Talent +0.5s Rolling Boulder Stun Duration replaced with -3s Boulder Smash Cooldown", t("SWAP")))
    W(ul_close())

    # Earthshaker
    W(hero_header("Earthshaker"))
    W(facet_header("earthshaker_slugger"))
    W(ul_open())
    W(li("Damage (Creep Death) decreased from 50/80/110/140 to 40/60/80/100", b([50, 80, 110, 140], [40, 60, 80, 100])))
    W(ul_close())
    W(ability("Fissure", slug="earthshaker_fissure"))
    W(ul_open())
    W(li("Damage increased from 110/160/210/260 to 110/170/230/290", b([110, 160, 210, 260], [110, 170, 230, 290])))
    W(li("Mana Cost decreased from 120/130/140/150 to 120/125/130/135", b([120, 130, 140, 150], [120, 125, 130, 135], l=True)))
    W(ul_close())
    W(ability("Enchant Totem", slug="earthshaker_enchant_totem"))
    W(ul_open())
    W(li("Mana Cost increased from 45/50/55/60 to 45/55/65/75", b([45, 50, 55, 60], [45, 55, 65, 75], l=True)))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 10 Talent Base Damage decreased from +30 to +25", b(30, 25)))
    W(ul_close())

    # Elder Titan
    W(hero_header("Elder Titan"))
    W(ability("Astral Spirit", slug="elder_titan_ancestral_spirit"))
    W(ul_open())
    W(li("Bonus Speed (Heroes) decreased from 5/6/7/8% to 4/5/6/7%", b([5, 6, 7, 8], [4, 5, 6, 7])))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 20 Talent +100% Cleave replaced with +350 Echo Stomp Wake Damage", t("SWAP")))
    W(li("Level 25 Talent +450 Echo Stomp Wake Damage replaced with +100% Cleave", t("SWAP")))
    W(ul_close())

    # Ember Spirit
    W(hero_header("Ember Spirit"))
    W(ability("Searing Chains", slug="ember_spirit_searing_chains"))
    W(ul_open())
    W(li("Unit Count decreased from 3 to 2", b(3, 2), extra=inline_note("Decreased from 4 to 3 when using Chain Gang facet — " + b(4, 3))))
    W(ul_close())
    W(ability("Flame Guard", slug="ember_spirit_flame_guard"))
    W(ul_open())
    W(li("Damage per second increased from 15/25/35/45 to 20/30/40/50", b([15, 25, 35, 45], [20, 30, 40, 50])))
    W(li("Magic Barrier increased from 60/135/210/285 to 60/140/220/300", b([60, 135, 210, 285], [60, 140, 220, 300])))
    W(ul_close())
    W(ability("Fire Remnant", slug="ember_spirit_fire_remnant"))
    W(ul_open())
    W(li("Cast Point decreased from 0.2s to 0s", b(0.2, 0, l=True), extra=inline_note("Activate Fire Remnant's Cast Point is unchanged")))
    W(ul_close())

    # Enchantress
    W(hero_header("Enchantress"))
    W(facet_header("enchantress_spellbound"))
    W(ul_open())
    W(li("Enchant: Attack Range bonus increased from 50/100/150/200 to 60/120/180/240", b([50, 100, 150, 200], [60, 120, 180, 240])))
    W(ul_close())
    W(ability("Rabble-Rouser", slug="enchantress_rabblerouser"))
    W(ul_open())
    W(li_formula("Bonus damage per Enchantress's hero level increased", "10% + 3% per level", "10% + 4% per level", lambda L: 10 + 3 * L, lambda L: 10 + 4 * L, value_fmt="{:g}%"))
    W(ul_close())
    W(ability("Impetus", slug="enchantress_impetus"))
    W(ul_open())
    W(li("No longer deals 2x damage to creeps", t("DEL"), extra=inline_note("Still does 2x damage to illusions")))
    W(ul_close())
    W(ability("Sproink", slug="enchantress_bunny_hop"))
    W(ul_open())
    W(li("Mana Cost increased from 50 to 60", b(50, 60, l=True)))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 20 Talent Untouchable Attack Slow decreased from +65 to +60", b(65, 60)))
    W(ul_close())

    # Enigma
    W(hero_header("Enigma"))
    W(ul_open())
    W(hero_stat_card())
    W(li("Base Damage increased by 12", bstat_h("Enigma", "AttackDamageMin", "7.37e", 12), extra=note_box(hero="Enigma", field="AttackDamageMin", before_patch="7.37e")))
    W(li("Damage at level 1 decreased by 1 (from 44-50 to 43-49)", br(44, 50, 43, 49)))
    W(li("Damage gain per level decreased from +5 to +3.2", b(5, 3.2)))
    W(li("Damage at level 30 decreased by 63 (from 217-223 to 154-160)", br(217, 223, 154, 160)))
    W(ul_close())
    W(ability("Event Horizon", slug="enigma_event_horizon"))
    W(ul_open())
    W(li("Move slow rescaled from 9/11/13/15% to 8/12/16/20%", b([9, 11, 13, 15], [8, 12, 16, 20])))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 15 Talent Malefice Instance Damage increased from +40 to +50", b(40, 50)))
    W(ul_close())

    # Faceless Void
    W(hero_header("Faceless Void"))
    W(ul_open())
    W(li("Base Agility increased from 19 to 21", b(19, 21)))
    W(ul_close())
    W(facet_header("faceless_void_chronosphere"))
    W(ul_open())
    W(li("Mana Cost decreased from 150/225/300 to 125/200/275", b([150, 225, 300], [125, 200, 275], l=True)))
    W(li("No longer freezes enemy ability and item cooldowns", t("DEL")))
    W(li("No longer suspends the duration of Time Dilation for affected units", t("DEL")))
    W(ul_close())
    # the old -> new card from the game files, as Tempest Double (owner 2026-11-06: "Time Zone в 7.38 не нужно old > new
    # карточками делать? А то много текста"); the rows the card shows stay hidden for the weights and the tag filters.
    # The card is the facet's ability itself: a facet header above it read "Time Zone" twice, the first one empty
    _tz_old, _tz_new = game_ability_pair("faceless_void_time_zone", "7.38")
    W(ability_change(
        old=dict(name="Time Zone", slug="faceless_void_time_zone", desc=_tz_old),
        new=dict(name="Time Zone", slug="faceless_void_time_zone", desc=_tz_new),
        summary="Ability reworked.",
        tag="rework",
        rows_first=lambda: [
            li("Now also suspends Time Dilation duration", t("NEW"), covered=True),
            li("Now also freezes enemy ability and item cooldowns", t("NEW"), covered=True),
            li("Now also accelerates ability and item cooldowns for allies. Cooldowns accelerate 4x faster", t("NEW"),
               covered=True),
            li("Mana Cost decreased from 150/225/300 to 125/200/275", b([150, 225, 300], [125, 200, 275], l=True)),
            li("Cooldown increased from 130/120/110s to 130/125/120s", b([130, 120, 110], [130, 125, 120], l=True)),
            li("Cast Range decreased from 625 to 500", b(625, 500)),
            li("Radius decreased from 900 to 700", b(900, 700), covered=True),
            li("Duration decreased from 5/5.5/6s to 3.75/4.25/4.75s", b([5, 5.5, 6], [3.75, 4.25, 4.75]),
               extra=inline_note("Now matches Chronosphere")),
            li("Movement Speed Manipulation rescaled from 50/60/70% to 60%", b([50, 60, 70], 60), covered=True),
            li("Cast Speed Manipulation increased from 40/50/60% to 60%", b([40, 50, 60], 60), covered=True),
            li("Turn Speed Manipulation increased from 40/50/60% to 60%", b([40, 50, 60], 60), covered=True),
            li("Projectile Speed Manipulation rescaled from 30/40/50% to 40%", b([30, 40, 50], 40), covered=True),
            li("No longer manipulates attack speed", t("DEL"), covered=True),
        ]))
    W(ability("Time Walk", slug="faceless_void_time_walk"))
    W(ul_open())
    W(li("Cooldown decreased from 24/18/12/6s to 21/16/11/6s", b([24, 18, 12, 6], [21, 16, 11, 6], l=True)))
    W(ul_close())
    W(ability("Time Dilation", slug="faceless_void_time_dilation"))
    W(ul_open())
    W(li("Recasting Time Dilation on an enemy will now add a separate, stacking debuff instead of refreshing the duration of the existing debuff", t("REWORK")))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 20 Talent +80 Attack Speed during Time Zone now affects only Faceless Void himself", t("NERF"), facet="faceless_void_time_zone"))
    W(ul_close())

    # Grimstroke
    W(hero_header("Grimstroke"))
    W(facet_header("grimstroke_fine_art"))
    W(ul_open())
    W(li("Stroke of Fate: Now displays a preview of the projectile trajectory", t("QoL")))
    W(ul_close())
    W(ability("Ink Swell", slug="grimstroke_spirit_walk"))
    W(ul_open())
    W(li("Aghanim's Shard now applies a basic dispel when Ink Swell is cast", t("NEW")))
    W(li("Aghanim's Shard Bonus damage increased from 30% to 40%", b(30, 40)))
    W(li("Aghanim's Shard Heal increased from 30% to 40%", b(30, 40)))
    W(li("Aghanim's Shard no longer applies a strong dispel when Ink Swell expires", t("DEL")))
    W(ul_close())

    # Gyrocopter
    W(hero_header("Gyrocopter"))
    W(ul_open())
    W(li("Base Agility decreased from 26 to 25", b(26, 25)))
    W(li("Agility gain increased from 3.1 to 3.2", b(3.1, 3.2)))
    W(ul_close())
    W(ability("Flak Cannon", slug="gyrocopter_flak_cannon"))
    W(ul_open())
    W(li("Mana Cost increased from 40/50/60/70 to 50/60/70/80", b([40, 50, 60, 70], [50, 60, 70, 80], l=True)))
    W(li("Aghanim's Scepter Side Gunner now has a visual model representing the side gunner", t("QoL")))
    W(ul_close())

    # Hoodwink
    W(hero_header("Hoodwink"))
    W(ul_open())
    W(li("Base Agility increased from 24 to 25", b(24, 25)))
    W(ul_close())
    W(facet_header("hoodwink_treebounce_trickshot"))
    W(ul_open())
    W(li("Removed", t("DEL")))
    W(ul_close())
    W(facet_header("hoodwink_hunter"))
    W(ul_open())
    W(li("Scurry: Active Cast/Attack Range rescaled from 100/150/200/250 to 75/150/225/300", b([100, 150, 200, 250], [75, 150, 225, 300])))
    W(ul_close())
    W(new_facet("hoodwink_hipshot", desc=[
        "Sharpshooter: Sharpshooter has 50% reduced cooldown. Turn Rate is improved by 33%. Max Damage, Max Debuff Duration, and Max Wind-Up Time are reduced by 25%" + " " + inline_note("Also affects Decoy"),
    ]))
    W(ability("Mistwoods Wayfarer", slug="hoodwink_mistwoods_wayfarer"))
    W(ul_open())
    W(li("Redirect Chance rescaled from 15/20/25/30% to 14/21/28/35%", b([15, 20, 25, 30], [14, 21, 28, 35])))
    W(ul_close())
    W(ability("Acorn Shot", slug="hoodwink_acorn_shot"))
    W(ul_open())
    W(li("Bonus Attack Range rescaled from 75/150/225/300 to 100", b([75, 150, 225, 300], 100)))
    W(li("Base Damage increased from 75% to 80%", b(75, 80)))
    W(ul_close())
    W(ability("Scurry", slug="hoodwink_scurry"))
    W(ul_open())
    W(li("All sources of evasion are doubled for the duration, including Redirect Chance from Mistwoods Wayfarer", t("NEW")))
    W(ul_close())
    W(ability("Sharpshooter", slug="hoodwink_sharpshooter"))
    W(ul_open())
    W(li("Aghanim's Scepter no longer decreases max wind-up time", t("DEL")))
    W(li("Aghanim's Scepter now increases movement speed slow by 20% (from 30/40/50% to 50/60/70%)", t("NEW")))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 10 Talent -2s Bushwhack Cooldown replaced with +1.5 Mana Regen", t("SWAP")))
    W(li("Level 10 Talent +1s Scurry Duration replaced with +1 Scurry Ability Charge", t("SWAP")))
    W(li("Level 20 Talent +125 Sharpshooter Max Damage replaced with Sharpshooter Provides Vision While Charging", t("SWAP"), extra=inline_note("Vision is provided along the Cast Indicator. Also Grants True Sight. Does Not Reveal Wards")))
    W(li("Level 25 Talent Sharpshooter Pierces Debuff Immunity replaced with +400 Sharpshooter Max Damage", t("SWAP")))
    W(ul_close())

    # Huskar
    W(hero_header("Huskar"))
    W(facet_group("huskar_bloodbath", "huskar_nothl_transfusion"))
    W(ul_open())
    W(li("Removed", t("DEL")))
    W(ul_close())
    W(new_facet("huskar_cauterize", desc=[
        "Berserker's Blood: Can be activated, consuming 30% of the current health. Instantly applies a Basic Dispel on Huskar, then after a 3s delay restores the consumed health and additionally heals him 5% of his Max HP for each dispelled debuff. Cooldown: 50/40/30/20s",
    ]))
    W(ability("Inner Fire", slug="huskar_inner_fire"))
    W(ul_open())
    W(li("Cast Point decreased from 0.5s to 0.35s", b(0.5, 0.35, l=True)))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 15 Talent Burning Spear Burn Damage increased from +4 to +5", b(4, 5)))
    W(li("Level 25 Talent Life Break Damage increased from +20% to +25%", b(20, 25)))
    W(ul_close())

    # Invoker
    W(hero_header("Invoker"))
    W(ul_open())
    W(hero_stat_card())
    W(li(attr_change("Universal", "Intelligence"), t("REWORK")))
    W(li("Added three orb-centered facets. Each provides an extra level for the specific orb, permanently improves an ability, and sets their own Aghanim's Scepter and Shard upgrades", t("NEW"), covered=True))
    W(li("Base Health Regen decreased from 0.5 to 0.25", b(0.5, 0.25)))
    W(li("Base Damage increased by 12-10", bstat_h("Invoker", "AttackDamageMin", "7.37e", 12), extra=note_box(hero="Invoker", field="AttackDamageMin", before_patch="7.37e")))
    W(li("Base Intelligence increased from 19 to 20", b(19, 20)))
    W(li("Strength gain decreased from 2.6 to 2.5", b(2.6, 2.5)))
    W(li("Agility gain increased from 1.8 to 2", b(1.8, 2)))
    W(li("Intelligence gain increased from 4.0 to 4.7", b(4, 4.7)))
    W(li("Damage gain per level decreased from +5.9 to +4.7", b(5.9, 4.7)))
    W(li("Damage at level 1 decreased by 4-6 (from 39-47 to 35-41)", br(39, 47, 35, 41)))
    W(li("Damage at level 30 decreased by 46 (from 224-232 to 180-186)", br(224, 232, 180, 186)))
    W(li("Aghanim's Scepter still provides +1 level to all orbs, but also provides an additional level to the orb of the chosen facet, allowing it to reach max level of 10", t("BUFF"), extra=inline_note("By default, Level 30 Invoker will have two orbs at level 7 and one facet-related orb at level 8. Buying Aghanim's Scepter will increase these levels to 8 and 10 respectively"), covered=True))
    W(ul_close())
    W(facet_group("invoker_agnostic", "invoker_elitist"))
    W(ul_open())
    W(li("Removed", t("DEL")))
    W(ul_close())
    W(new_facet("invoker_quas_focus", desc=[
        "Quas: When Invoker reaches level 6, he gains a bonus level of Quas without spending a skill point. Also increases its max level up to 8",
        "Quas: Aghanim's Scepter grants 1 additional current level, and increases max level to 10",
        "Cold Snap: Invoker heals for 13-130 health (depending on level of Quas) whenever Cold Snap triggers" + " " + inline_note("Healing effect is now exclusive to this Facet"),
        "Ghost Walk: Can be upgraded with Aghanim's Scepter. When cast, the effect is also applied to all allied heroes and forge spirits within a 600 radius. Allies and spirits have a 0.5s fade time and 20s duration",
        "Ice Wall: Can be upgraded with Aghanim's Shard. Enemy heroes that stay in Ice Wall for longer than 3s freeze, becoming rooted for 1.5s and taking 300 magic damage. Also increases wall's radial thickness by 40 and length by 160",
    ]))
    W(new_facet("invoker_wex_focus", desc=[
        "E.M.P.: Can be upgraded with Aghanim's Shard. Increases Burn Damage from 60% to 90% and pulls units to its center at 150 units per second" + " " + inline_note("Unchanged from previous Shard upgrade, but made exclusive to this facet"),
        "Wex: When Invoker reaches level 6, he gains a bonus level of Wex without spending a skill point. Also increases its max level up to 8",
        "Wex: Aghanim's Scepter grants 1 additional current level, and increases max level to 10",
        "Alacrity: Grants bonus 50-140 attack range (depending on level of Wex) when cast on Invoker or any ranged units under his control",
        "Tornado: Can be upgraded with Aghanim's Scepter. Tornado creates smaller twisters along its path every 300 units. Each twister lasts for the duration of Tornado, and persists for 4 additional seconds after the tornado is destroyed, dealing 120 damage per second in a 150 radius. Twisters have ground vision in a 50 radius around them. Damage interval: 0.25s. Damage from multiple twisters stack. Twisters deal half damage to creeps",
    ]))
    W(new_facet("invoker_exort_focus", desc=[
        "Sun Strike: Now Aghanim's Scepter grants Cataclysm exclusively with this facet. Cooldown decreased from 100s to 60s, Min/Max Distance decreased from 160/200 to 90/180, Sun Strike damage decreased from 100% to 75%",
        "Exort: When Invoker reaches level 6, he gains a bonus level of Exort without spending a skill point. Also increases its max level up to 8",
        "Exort: Aghanim's Scepter grants 1 additional current level, and increases max level to 10",
        "Chaos Meteor: Increases meteor's radius by 30 and travel distance by 200",
        "Sun Strike: Can be upgraded with Aghanim's Shard. Causes Sun Strike to summon the current level of Forge Spirit at the location when damaging a real enemy Hero" + " " + inline_note("This effect spawns 1 Forge Spirit per Sun Strike, no matter the number of heroes hit or current Forge Spirit Count. This is also true for each Sun Strike created by Cataclysm, summoning 2 spirits if both strikes hit the same hero"),
    ]))
    W(ability("Mastermind", slug="invoker_mastermind", innate=True))
    W(ul_open())
    W(li("Removed", t("DEL"), extra=inline_note("Now Invoke is classified as Invoker's only innate ability")))
    W(ul_close())
    W(ability("Quas", slug="invoker_quas"))
    W(ul_open())
    W(li("Each active orb now provides 1/2/3/4/5/6/7/8/9/10 Health Regen by default", t("NEW")))
    W(li("Leveling up Quas now provides +1 Strength by default", t("NEW")))
    W(ul_close())
    W(ability("Wex", slug="invoker_wex"))
    W(ul_open())
    W(li("Each active orb now provides 0.6/1.2/1.8/2.4/3/3.6/4.2/4.8/5.4/6% bonus movement speed by default", t("NEW")))
    W(li("Leveling up Wex now provides +1 Agility by default", t("NEW")))
    W(ul_close())
    W(ability("Exort", slug="invoker_exort"))
    W(ul_open())
    W(li("Each active orb now provides 1/3/5/7/9/11/13/15/17/19 bonus damage by default", t("NEW")))
    W(li("Leveling up Exort now provides +1 Intelligence by default", t("NEW")))
    W(ul_close())
    W(ability_group(("Cold Snap", "invoker_cold_snap"), ("Ghost Walk", "invoker_ghost_walk"), ("Tornado", "invoker_tornado"), ("E.M.P.", "invoker_emp"), ("Alacrity", "invoker_alacrity"), ("Chaos Meteor", "invoker_chaos_meteor"), ("Sun Strike", "invoker_sun_strike"), ("Forge Spirit", "invoker_forge_spirit"), ("Ice Wall", "invoker_ice_wall")))
    W(ul_open())
    W(li_level_values("Added values for ", "levels 9 and 10", [('invoker_cold_snap', 'Cold Snap', 'Duration', 'invoker_quas', '3.0 3.4 3.8 4.2 4.6 5.0 5.4 5.8 6.2 6.6', 's'), ('invoker_cold_snap', 'Cold Snap', 'Freeze Cooldown', 'invoker_quas', '0.80 0.77 0.74 0.71 0.68 0.65 0.62 0.59 0.56 0.53', 's'), ('invoker_cold_snap', 'Cold Snap', 'Freeze Damage', 'invoker_quas', '8 16 24 32 40 48 56 64 68 72', ''), ('invoker_ghost_walk', 'Ghost Walk', 'Enemy Slow', 'invoker_quas', '20 25 30 35 40 45 50 55 60 65', '%'), ('invoker_ghost_walk', 'Ghost Walk', 'Mana Regen', 'invoker_wex', '2 4 6 8 10 12 14 16 18 20', ''), ('invoker_ghost_walk', 'Ghost Walk', 'Self speed', 'invoker_wex', '-20 -15 -10 -5 0 5 10 15 20 25', '%'), ('invoker_tornado', 'Tornado', 'Travel Distance', 'invoker_wex', '1500 1800 2100 2400 2700 3000 3300 3600 3900 4200', ''), ('invoker_tornado', 'Tornado', 'Lift Time', 'invoker_quas', '1.2 1.4 1.6 1.8 2 2.2 2.4 2.6 2.8 3.0', 's'), ('invoker_tornado', 'Tornado', 'Damage', 'invoker_wex', '45 90 135 180 225 270 315 360 405 450', ''), ('invoker_emp', 'E.M.P.', 'Mana Burned', 'invoker_wex', '100 175 250 325 400 475 550 625 700 775', ''), ('invoker_alacrity', 'Alacrity', 'Bonus Attack Speed', 'invoker_wex', '10 22 34 46 58 70 82 94 106 118', ''), ('invoker_alacrity', 'Alacrity', 'Bonus Damage', 'invoker_exort', '10 22 34 46 58 70 82 94 106 118', ''), ('invoker_chaos_meteor', 'Chaos Meteor', 'Travel Distance', 'invoker_wex', '465 615 780 930 1095 1245 1410 1575 1725 1890', ''), ('invoker_chaos_meteor', 'Chaos Meteor', 'Contact Damage', 'invoker_exort', '55 80 105 130 155 180 205 220 235 250', ''), ('invoker_chaos_meteor', 'Chaos Meteor', 'Burn Damage per Second', 'invoker_exort', '10 15 20 25 30 35 40 45 50 55', ''), ('invoker_sun_strike', 'Sun Strike', 'Damage', 'invoker_exort', '200 250 300 350 400 450 500 550 600 650', ''), ('invoker_forge_spirit', 'Forge Spirit', 'Mana', 'invoker_exort', '100 150 200 250 300 350 400 450 500 550', ''), ('invoker_forge_spirit', 'Forge Spirit', 'Armor', 'invoker_exort', '0 1 2 3 4 5 6 7 8 9', ''), ('invoker_forge_spirit', 'Forge Spirit', 'Attack Range', 'invoker_quas', '300 365 430 495 560 625 690 755 820 885', ''), ('invoker_forge_spirit', 'Forge Spirit', 'Health', 'invoker_quas', '300 400 500 600 700 800 900 1000 1100 1200', ''), ('invoker_forge_spirit', 'Forge Spirit', 'Melting Strike Armor Reduction per Stack', 'invoker_exort', '0.8 0.9 1 1.1 1.2 1.3 1.4 1.5 1.6 1.7', ''), ('invoker_forge_spirit', 'Forge Spirit', 'Damage', 'invoker_exort', '20 30 40 50 60 70 80 90 100 110', ''), ('invoker_forge_spirit', 'Forge Spirit', 'Duration', 'invoker_quas', '10 20 30 40 50 60 70 80 90 100', 's'), ('invoker_forge_spirit', 'Forge Spirit', 'Spirit count', 'invoker_quas', '1 1 1 2 2 2 2 3 3 3', ''), ('invoker_ice_wall', 'Ice Wall', 'Movement Slow', 'invoker_quas', '20 40 60 80 100 120 140 160 180 200', '%'), ('invoker_ice_wall', 'Ice Wall', 'Wall duration', 'invoker_quas', '3.0 4.0 5.0 6.0 7.0 8.0 9.0 10.0 11.0 12.0', 's'), ('invoker_ice_wall', 'Ice Wall', 'Damage per second', 'invoker_exort', '8 16 24 32 40 48 56 64 72 80', '')], new_from=9, tag=t("NEW")))
    W(ul_close())
    W(ability("Cold Snap", slug="invoker_cold_snap"))
    W(ul_open())
    # [patchnotes: belongs to invoker_forge_spirit]
    W(li("No longer heals Invoker when dealing damage by default", t("DEL")))
    W(ul_close())
    W(ability("Ghost Walk", slug="invoker_ghost_walk"))
    W(ul_open())
    # [patchnotes: belongs to invoker_forge_spirit]
    W(li("Health Regeneration per Quas level rescaled from 3/6/9/12/15/18/21/24 to 2/4/6/8/10/12/14/16/18/20", b([3, 6, 9, 12, 15, 18, 21, 24], [2, 4, 6, 8, 10, 12, 14, 16, 18, 20])))
    W(li("Self Speed rescaled from -15/-10/-5/0/5/10/15/20% to -20/-15/-10/-5/0/5/10/15/20/25%", b([-15, -10, -5, 0, 5, 10, 15, 20], [-20, -15, -10, -5, 0, 5, 10, 15, 20, 25])))
    W(ul_close())
    W(ability("Forge Spirit", slug="invoker_forge_spirit"))
    W(ul_open())
    W(li("Forge Spirit's Base Mana decreased from 5 to 0", b(5, 0), extra=inline_note("Previously it resulted in Forge Spirit having 5 more mana than intended")))
    W(li("Duration rescaled from 20/30/40/50/60/70/80/90s to 10/20/30/40/50/60/70/80/90/100s", b([20, 30, 40, 50, 60, 70, 80, 90], [10, 20, 30, 40, 50, 60, 70, 80, 90, 100])))
    W(li("Damage rescaled from 22/32/42/52/62/72/82/92 to 20/30/40/50/60/70/80/90/100/110", b([22, 32, 42, 52, 62, 72, 82, 92], [20, 30, 40, 50, 60, 70, 80, 90, 100, 110])))
    W(li("Forge Spirit Count is changed to 1/1/1/2/2/2/2/3/3/3. These values are true for both Quas and Exort, but the ability will use one with the lowest level", t("REWORK")))
    W(ul_close())
    W(ability("Ice Wall", slug="invoker_ice_wall"))
    W(ul_open())
    W(li("Duration rescaled from 3/4.5/6/7.5/9/10.5/12s to 3/4/5/6/7/8/9/10/11/12s", b([3, 4.5, 6, 7.5, 9, 10.5, 12], [3, 4, 5, 6, 7, 8, 9, 10, 11, 12])))
    W(li("Damage per second increased from 6/12/18/24/30/36/42/48 to 8/16/24/32/40/48/56/64/72/80", b([6, 12, 18, 24, 30, 36, 42, 48], [8, 16, 24, 32, 40, 48, 56, 64, 72, 80])))
    W(li("Flat AoE bonuses (like those granted by Gleipnir) no longer increase radial thickness of the wall, but instead increase length of the entire wall", t("REWORK"), examples={'Gleipnir': 'Gleipnir'}))
    W(ul_close())
    W(ability("Deafening Blast", slug="invoker_deafening_blast"))
    W(ul_open())
    W(li("Damage increased from 60/100/140/180/220/260/300/340 to 70/110/150/190/230/270/310/350/390/430", b([60, 100, 140, 180, 220, 260, 300, 340], [70, 110, 150, 190, 230, 270, 310, 350, 390, 430])))
    W(li("Knockback Duration increased from 0.2/0.4/0.6/0.8/1/1.2/1.4/1.6s to 1.1/1.2/1.3/1.4/1.5/1.6/1.7/1.8/1.9/2s", b([0.2, 0.4, 0.6, 0.8, 1, 1.2, 1.4, 1.6], [1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.7, 1.8, 1.9, 2])))
    W(li("Disarm Duration rescaled from 1.25/2/2.75/3.5/4.25/5/5.75/6.5s to 1.5/2/2.5/3/3.5/4/4.5/5/5.5/6s", b([1.25, 2, 2.75, 3.5, 4.25, 5, 5.75, 6.5], [1.5, 2, 2.5, 3, 3.5, 4, 4.5, 5, 5.5, 6])))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 15 Talent +1 Forged Spirit replaced with -4s Sun Strike Cooldown", t("SWAP"), extra=inline_note("Doesn't affect Cataclysm")))
    W(li("Level 25 Talent 2x Quas/Wex/Exort Active Bonuses is now set for all facets", t("BUFF"), extra=inline_note("Removed alternative 2x Quas/Wex/Exort Passive Bonuses talent")))
    W(ul_close())

    # Io
    W(hero_header("Io"))
    W(ul_open())
    W(hero_stat_card())
    W(li("Base Damage increased by 7", bstat_h("Io", "AttackDamageMin", "7.37e", 7), extra=note_box(hero="Io", field="AttackDamageMin", before_patch="7.37e")))
    W(li("Damage at level 1 increased by 4 (from 41-47 to 45-51)", br(41, 47, 45, 51)))
    W(li("Strength gain increased from 2.7 to 3.0", b(2.7, 3)))
    W(li("Damage gain per level decreased from +4.2 to +2.8", b(4.2, 2.8)))
    W(li("Damage at level 30 decreased by 46 (from 192-198 to 146-152)", br(192, 198, 146, 152)))
    W(ul_close())
    W(ability("Tether", slug="wisp_tether"))
    W(ul_open())
    W(li("Aghanim's Shard: Deals 120 damage per second to enemies touching it. 50% of the damage dealt heals Io. This is considered a pseudo-lifesteal", t("NEW"), extra=inline_note("It's amplified by spell lifesteal and healing amplification but does not have a creep penalty")))
    W(li("Enemy Move/Attack Slow increased from 10/20/30/40% to 15/30/45/60%", b([10, 20, 30, 40], [15, 30, 45, 60])))
    W(li("No longer deals 15/25/35/45 Damage per second to enemies by default", t("DEL")))
    W(li("Upon casting Tether, Io now has a buff that shows Tether's remaining cooldown. This buff is only visible to Io and Io's allies", t("QoL")))
    W(ul_close())
    W(ability("Overcharge", slug="wisp_overcharge"))
    W(ul_open())
    W(li("No longer upgraded with Aghanim's Shard", t("DEL")))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 10 Talent +15% Tether Enemy Slow replaced with +1.5s Overcharge Duration", t("SWAP")))
    W(li("Level 25 Talent +400 Health to Tethered Units replaced with Unslowable during Overcharge", t("SWAP")))
    W(ul_close())

    # Jakiro
    W(hero_header("Jakiro"))
    W(ul_open())
    W(li("Now always attacks with his ice head first, then his fire head", t("NEW"), extra=inline_note("The cooler head prevailed!")))
    W(ul_close())
    W(facet_group("jakiro_fire", "jakiro_ice"))
    W(ul_open())
    W(li("Removed", t("DEL")))
    W(ul_close())
    W(new_facet("jakiro_twin_terror", desc=[
        "Double Trouble: Damage penalty is decreased from 50% to 40% and improves even further by 5% per Macropyre level" + " " + b(50, 40, l=True) + " " + inline_note("Total damage penalty decreased from 50% to 40/35/30/25% — " + b(50, [40, 35, 30, 25], l=True)),
    ]))
    W(new_facet("jakiro_ice_breaker", desc=[
        "Ice Path: While the path exists, ability is replaced with a sub-ability, which allows Jakiro to detonate his Ice Path early",
        "Ice Path: Path Duration increased from 3/3.5/4/4.5s to 6s" + " " + b([3, 3.5, 4, 4.5], 6),
        "Ice Path: Upon expiration, Ice Path detonates, dealing an additional 75/125/175/225 damage and stunning enemies for 0.5s a second time",
    ]))
    W(ability_group(("Liquid Fire", "jakiro_liquid_fire"), ("Liquid Frost", "jakiro_liquid_ice")))
    W(ul_open())
    W(li("Both Liquid Fire and Liquid Frost abilities are now available to the hero at the same time. They have a shared level and cooldown. This results in swapping special attacks: Liquid Frost is always applied with the first attack, Liquid Fire - with the second, whenever applicable", t("REWORK")))
    W(li("Aghanim's Shard reworked: Makes Liquid Fire and Liquid Frost abilities not share cooldowns", t("REWORK")))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 25 Talent Grants Liquid Fire/Frost replaced with +2.5% Liquid Fire and Frost Max Health Damage", t("SWAP")))
    W(ul_close())

    # Juggernaut
    W(hero_header("Juggernaut"))
    W(ability("Omnislash", slug="juggernaut_omni_slash"))
    W(ul_open())
    W(li("Cast Range increased from 350 to 450", b(350, 450), extra=inline_note("Now matches cast range of Swiftslash")))
    W(ul_close())
    W(ability("Swiftslash", slug="juggernaut_swift_slash"))
    W(ul_open())
    W(li("Cooldown increased from 20s to 25s", b(20, 25, l=True)))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 20 Talent +50% Blade Dance Lifesteal replaced with +2 Healing Ward Hits to Kill", t("SWAP")))
    W(li("Level 25 Talent +2 Healing Ward Hits to Kill replaced with +50% Blade Dance Lifesteal", t("SWAP")))
    W(li("Level 10 Talent Healing Ward Cooldown Reduction increased from 10s to 12s", b(10, 12)))
    W(ul_close())

    # Keeper of the Light
    W(hero_header("Keeper of the Light"))
    W(ul_open())
    W(li("Intelligence gain increased from 3.2 to 3.3", b(3.2, 3.3)))
    W(ul_close())
    W(ability_change(
        old=dict(
            name="Mana Magnifier", slug="keeper_of_the_light_mana_magnifier", innate=True,
            desc=[
                "Passive.",
                "Allies within <b>900</b> range of Keeper of the Light have <b>15%</b> more mana. Lingers for 5 seconds.",
            ],
        ),
        new=dict(
            name="Special Reserve", slug="keeper_of_the_light_special_reserve", innate=True,
            desc=[
                "Passive, can't be leveled up.",
                "Keeper of the Light cannot go below <b>75</b> mana.",
            ],
        ),
        summary="New innate ability.",
        tag="new",
    ))
    W(ability("Blinding Light", slug="keeper_of_the_light_blinding_light"))
    W(ul_open())
    W(li("Cooldown decreased from 25/22/19/16s to 24/21/18/15s", b([25, 22, 19, 16], [24, 21, 18, 15], l=True)))
    W(li("Miss Chance increased from 40% to 45%", b(40, 45)))
    W(ul_close())
    W(ability("Spirit Form", slug="keeper_of_the_light_spirit_form"))
    W(ul_open())
    W(li("Movement Speed Bonus decreased from 15/20/25% to 10/15/20%", b([15, 20, 25], [10, 15, 20])))
    W(ul_close())

    # Kez
    W(hero_header("Kez"))
    W(ul_open())
    W(li("Base Armor decreased by 1", bstat_h("Kez", "ArmorPhysical", "7.37e", -1), extra=note_box(hero="Kez", field="ArmorPhysical", before_patch="7.37e")))
    W(li("Base Agility increased from 26 to 27", b(26, 27)))
    W(li("Base Movement Speed decreased from 320 to 315", b(320, 315)))
    W(ul_close())
    W(facet_header("kez_default"))
    W(ul_open())
    W(li("Removed", t("DEL")))
    W(ul_close())
    W(new_facet("kez_flutter", desc=[
        "Switch Discipline: Kez deals 12% more damage on the first attack or ability after switching to Katana, and gains 12% bonus movement speed for 2 seconds after switching to Sai" + " " + inline_note("Katana's bonus has no expiration time. Sai's bonus is disabled when switching to Katana"),
    ]))
    W(new_facet("kez_shadowhawk", desc=[
        "Shodo Sai: Triggering a Shodo Sai Mark from invisibility deals 50% more critical damage. When Kez triggers a Shodo Sai Mark, reduce the cooldown of both Shodo Sai and Kazurai Katana by 20/30/40/50%",
    ]))
    W(ability("Switch Discipline", slug="kez_switch_weapons"))
    W(ul_open())
    W(li("Katana Bonus Damage decreased from 20% to 12%", b(20, 12)))
    W(ul_close())
    W(ability("Grappling Claw", slug="kez_grappling_claw"))
    W(ul_open())
    W(li("Lifesteal on attack rescaled from 100% to 50/75/100/125%", b(100, [50, 75, 100, 125])))
    W(li("No longer grants flat bonus hero lifesteal", t("DEL")))
    W(ul_close())
    W(ability("Kazurai Katana", slug="kez_kazurai_katana"))
    W(ul_open())
    W(li("Aghanim's Shard Cast Range increased from 150 to 200", b(150, 200)))
    W(li("Aghanim's Shard cooldown increased from 5s to 20/15/10/5s", b(5, [20, 15, 10, 5], l=True)))
    W(ul_close())
    W(ability("Raptor Dance", slug="kez_raptor_dance"))
    W(ul_open())
    W(li("Now follows global Lifesteal rules (as a result, gained creep penalty)", t("NERF")))
    W(li("Now provides a basic dispel and 0.1s invulnerability period on cast, and complete magic damage immunity for the duration", t("NEW")))
    W(li("No longer provides debuff immunity and a hard dispel", t("DEL")))
    W(ul_close())
    W(ability("Falcon Rush", slug="kez_falcon_rush"))
    W(ul_open())
    W(li('Rush Range decreased from <span class="wrong-word">575</span> to 525', b(650, 525),
         extra=note_box('This change is wrongly stated. The real change is 650 &rarr; 525')))
    W(li("Sai Base Attack Rate increased from 1.2/1.1/1.0/0.9s to 1.3/1.2/1.1/1s", b([1.2, 1.1, 1, 0.9], [1.3, 1.2, 1.1, 1], l=True)))
    W(li("Katana Base Attack Rate increased from 1.4/1.3/1.2/1.1s to 1.5/1.4/1.3/1.2s", b([1.4, 1.3, 1.2, 1.1], [1.5, 1.4, 1.3, 1.2], l=True)))
    W(li("Attack Speed Factor increased from 6/7/8/9% to 6/8/10/12%", b([6, 7, 8, 9], [6, 8, 10, 12])))
    W(li("Can now change targets while rushing", t("NEW")))
    W(ul_close())
    W(ability("Talon Toss", slug="kez_talon_toss"))
    W(ul_open())
    W(li("Now deals physical damage", t("REWORK")))
    W(ul_close())
    W(ability("Shodo Sai", slug="kez_shodo_sai"))
    W(ul_open())
    W(li("Aghanim's Shard no longer grants bonus movement speed", t("DEL")))
    W(li("No longer slows Marked targets", t("DEL")))
    W(ul_close())

    # Kunkka
    W(hero_header("Kunkka"))
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 10 Talent +25% X Marks the Spot Move Speed replaced with -15s Admiral's Rum Cooldown", t("SWAP")))
    W(li("Level 15 Talent Tidebringer Damage increased from +60 to +70", b(60, 70)))
    W(li("Level 15 Talent Torrent Damage/Knock Up Duration increased from +20% to +25%", b(20, 25)))
    W(li("Level 25 Talent Tidebringer Cleave Damage increased from +100% to +120%", b(100, 120)))
    W(ul_close())

    # Legion Commander
    W(hero_header("Legion Commander"))
    W(ul_open())
    W(li("Base Strength increased from 23 to 24", b(23, 24)))
    W(ul_close())
    W(facet_header("legion_commander_spoils_of_war"))
    W(ul_open())
    W(li("Duel: Now if Legion Commander wins, also automatically casts Press the Attack on her and all assisting allies", t("NEW")))
    W(ul_close())
    W(ability("Overwhelming Odds", slug="legion_commander_overwhelming_odds"))
    W(ul_open())
    W(li("Mana Cost rescaled from 100/110/120/130 to 90/105/120/135", b([100, 110, 120, 130], [90, 105, 120, 135], l=True)))
    W(ul_close())
    W(ability("Moment of Courage", slug="legion_commander_moment_of_courage"))
    W(ul_open())
    W(li("Now follows global Lifesteal rules (as a result, gained 40% creep penalty)", t("NERF")))
    W(ul_close())
    W(ability("Duel", slug="legion_commander_duel"))
    W(ul_open())
    W(li("Cast Range decreased from 200/250/300 to 200", b([200, 250, 300], 200)))
    W(li("Duration rescaled from 3.75/4.5/5.25s to 4/4.5/5s", b([3.75, 4.5, 5.25], [4, 4.5, 5])))
    W(li("Aghanim's Scepter duration bonus decreased from +2.25s to +2s", b(2.25, 2), extra=inline_note("Total Scepter Duration decreased from 6/6.75/7.5s to 6/6.5/7s — " + b([6, 6.75, 7.5], [6, 6.5, 7]))))
    W(li("Aghanim's Shard Bonus Damage per win decreased from +8 to +5", b(8, 5)))
    W(li("No longer casts Press the Attack on victory by default", t("DEL")))
    W(li("Aghanim's Scepter Debuff Immunity now has more prominent visual effects", t("QoL")))
    W(ul_close())

    # Leshrac
    W(hero_header("Leshrac"))
    W(facet_header("leshrac_attacks_mana"))
    W(ul_open())
    W(li("Damage as mana restore increased from 10/14/18/22% to 10/18/26/34%", b([10, 14, 18, 22], [10, 18, 26, 34])))
    W(ul_close())
    W(ability("Defilement", slug="leshrac_defilement"))
    W(ul_open())
    W(li("AoE per Intelligence increased from 0.4 to 0.7", b(0.4, 0.7)))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 15 Talent +10% Movement Speed during Pulse Nova replaced with +10% Damage Reduction during Pulse Nova", t("SWAP")))
    W(li("Level 20 Talent +20% Damage Reduction during Pulse Nova replaced with Diabolic Edict Hits an Additional Target", t("SWAP")))
    W(ul_close())

    # Lich
    W(hero_header("Lich"))
    W(ability("Frost Shield", slug="lich_frost_shield"))
    W(ul_open())
    W(li("Cast Range decreased from 1000 to 800", b(1000, 800)))
    W(li("Duration decreased from 5/6/7/8s to 4/5/6/7s", b([5, 6, 7, 8], [4, 5, 6, 7])))
    W(ul_close())
    W(ability("Sinister Gaze", slug="lich_sinister_gaze"))
    W(ul_open())
    W(li("Now requires Aghanim's Scepter to cast other abilities during channeling", t("NERF")))
    W(li("Mana Cost decreased from 50/60/70/80 to 25", b([50, 60, 70, 80], 25, l=True)))
    W(li("Mana Drain Per Second increased from 12% to 15%", b(12, 15)))
    W(li("No longer deals damage to creeps", t("DEL")))
    W(ul_close())
    W(ability("Chain Frost", slug="lich_chain_frost"))
    W(ul_open())
    W(li("Bounce Distance decreased from 600 to 550", b(600, 550)))
    W(ul_close())
    W(ability("Ice Spire", slug="lich_ice_spire"))
    W(ul_open())
    W(li("Now the spire is damaged by 1 hero attack damage every time Chain Frost orb bounces off of it", t("NERF")))
    W(li("Effect Radius decreased from 750 to 550", b(750, 550)))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 25 Talent Chain Frost Unlimited Bounces replaced with +100 Chain Frost Incremental Damage", t("SWAP")))
    W(ul_close())

    # Lifestealer
    W(hero_header("Lifestealer"))
    W(ul_open())
    W(li("Base Movement Speed decreased from 320 to 315", b(320, 315)))
    W(ul_close())
    W(facet_group("life_stealer_rage", "life_stealer_rage_dispell"))
    W(ul_open())
    W(li("Removed", t("DEL"), extra=inline_note("Rage remains as Lifestealer's default basic ability")))
    W(ul_close())
    W(new_facet("life_stealer_fleshfeast", desc=[
        "Feast: Max HP per Hero Kill increased from 15 to 25/35/45/55 depending on the current level of Infest" + " " + b(15, [25, 35, 45, 55]),
        "Open Wounds: Cooldown is reset if a hero dies while afflicted by Open Wounds",
    ]))
    W(new_facet("life_stealer_gorestorm", desc=[
        "Infest: Allows the ability to be used on Ancient creeps",
        "Infest: Consuming creep drenches affected enemies in blood for 3 seconds. Drenched enemies take damage equal to 25% of the host's remaining health over the duration",
        "Infest: When cast with Aghanim's Scepter, Gorestorm damage is equal to 25% of the damage done to the hosted enemy hero by Lifestealer over the duration of Infest" + " " + inline_note("Gorestorm counts any damage done by Lifestealer, including item effects and attack modifiers"),
    ]))
    W(ability("Feast", slug="life_stealer_feast"))
    W(ul_open())
    W(li("Max Health Gained now added to the post-game screen", t("QoL")))
    W(ul_close())
    W(ability("Infest", slug="life_stealer_infest"))
    W(ul_open())
    W(li("Can no longer target Ancient creeps by default", t("DEL")))
    W(li("Infested Creeps now lose 2/1/0% of their max HP each second", t("NERF")))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 10 Talent +150 Infest Damage replaced with +4 All Stats", t("SWAP")))
    W(ul_close())

    # Lina
    W(hero_header("Lina"))
    W(ability("Fiery Soul", slug="lina_fiery_soul"))
    W(ul_open())
    W(li("Move Speed Bonus per stack decreased from 1.5/2/2.5/3% to 1/1.5/2/2.5%", b([1.5, 2, 2.5, 3], [1, 1.5, 2, 2.5])))
    W(li("No longer upgraded with Aghanim's Shard", t("DEL")))
    W(ul_close())
    W(ability("Laguna Blade", slug="lina_laguna_blade"))
    W(ul_open())
    W(li("Aghanim's Shard: 75% of the damage dealt is converted to an all damage barrier for Lina. Barrier lasts for 10s", t("NEW")))
    W(ul_close())
    W(ability("Flame Cloak", slug="lina_flame_cloak"))
    W(ul_open())
    W(li("Duration decreased from 8s to 7s", b(8, 7)))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 25 Talent 125% Laguna Blade Damage into Barrier replaced with +60% Combustion Overheat Damage", t("SWAP")))
    W(li("Level 10 Talent Dragon Slave Cooldown Reduction decreased from 3.5s to 3s", b(3.5, 3)))
    W(li("Level 20 Talent Laguna Blade Cooldown Reduction decreased from 25s to 20s", b(25, 20)))
    W(ul_close())

    # Lion
    W(hero_header("Lion"))
    W(ability("Mana Drain", slug="lion_mana_drain"))
    W(ul_open())
    W(li("No longer instantly kills enemy illusions", t("DEL")))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 10 Talent +65 Earth Spike Damage replaced with +20 Movement Speed", t("SWAP")))
    W(li("Level 15 Talent +70 Max Health Per Finger of Death Kill replaced with +15% To Hell And Back Debuff/Spell Amp", t("SWAP")))
    W(ul_close())

    # Lone Druid
    W(hero_header("Lone Druid"))
    W(ul_open())
    W(hero_stat_card())
    W(li(attr_change("Universal", "Agility"), t("REWORK"), extra=inline_note("Spirit Bear remains a Universal Hero")))
    W(li("Base Damage increased by 17", bstat_h("Lone Druid", "AttackDamageMin", "7.37e", 17), extra=note_box(hero="Lone Druid", field="AttackDamageMin", before_patch="7.37e")))
    W(li("Base Strength decreased from 20 to 18", b(20, 18)))
    W(li("Strength gain increased from 1.8 to 2.5", b(1.8, 2.5)))
    W(li("Agility gain increased from 2.0 to 2.8", b(2, 2.8)))
    W(li("Intelligence gain decreased from 2.0 to 1.4", b(2, 1.4)))
    W(li("Damage gain per level decreased from +4.1 to +2.8", b(4.1, 2.8)))
    W(li("Damage at level 30 decreased by 52 (from 185-189 to 133-137)", br(185, 189, 133, 137)))
    W(li("Damage at level 1 unchanged (38-42)", t("MISC")))
    W(ul_close())
    W(facet_header("lone_druid_unbearable"))
    W(ul_open())
    W(li("Removed", t("DEL"), extra=inline_note("It's a facet's name, not the description")))
    W(ul_close())
    W(facet_header("lone_druid_bear_necessities"))
    W(ul_open())
    W(li("Stat Bonus increased from 30/45/60/75% to 45/55/65/75%", b([30, 45, 60, 75], [45, 55, 65, 75])))
    W(ul_close())
    W(ability_change(
        old=dict(
            name="Gift Bearer", slug="lone_druid_gift_bearer", innate=True,
            desc=[
                "Passive.",
                "Lone Druid can re-roll his Neutral Token once per tier.",
            ],
        ),
        new=dict(
            name="Gift Bearer", slug="lone_druid_gift_bearer", innate=True,
            desc=[
                "Passive.",
                "Lone Druid's Spirit Bear receives a copy of his Neutral Item that has an independent cooldown.",
            ],
        ),
        summary="Reworked",
        tag="rework",
    ))
    W(ability("Spirit Link", slug="lone_druid_spirit_link"))
    W(ul_open())
    W(li("Now follows global Lifesteal rules (as a result, gained 40% creep penalty)", t("NERF")))
    W(ul_close())

    # Luna
    W(hero_header("Luna"))
    W(facet_header("luna_moonshield"))
    W(ul_open())
    W(li("Lunar Orbit: Damage Reduction increased from 10/15/20/25% to 15/20/25/30%", b([10, 15, 20, 25], [15, 20, 25, 30])))
    W(ul_close())
    W(ability("Lunar Orbit", slug="luna_lunar_orbit"))
    W(ul_open())
    W(li("Collision Damage increased from 20/25/30/35% to 22/28/34/40%", b([20, 25, 30, 35], [22, 28, 34, 40])))
    W(li("Collision Radius increased from 150 to 175", b(150, 175)))
    W(li("Improved Glaive collision behavior for orbiting Glaives", t("QoL")))
    W(li("Aghanim's Shard Collision Damage Bonus increased from +15% to +20%", b(15, 20), extra=inline_note("Total Collision Damage with Shard increased from 35/40/45/50% to 42/48/54/60% — " + b([35, 40, 45, 50], [42, 48, 54, 60]))))
    W(ul_close())

    # Lycan
    W(hero_header("Lycan"))
    W(ul_open())
    W(hero_stat_card())
    W(li(attr_change("Universal", "Strength"), t("REWORK")))
    W(li("Base Damage increased by 20", bstat_h("Lycan", "AttackDamageMin", "7.37e", 20), extra=note_box(hero="Lycan", field="AttackDamageMin", before_patch="7.37e")))
    W(li("Strength gain increased from 3.0 to 3.4", b(3, 3.4)))
    W(li("Agility gain decreased from 1.8 to 1.7", b(1.8, 1.7)))
    W(li("Intelligence gain increased from 1.2 to 1.7", b(1.2, 1.7)))
    W(li("Damage gain per level decreased from +4.2 to +3.4", b(4.2, 3.4)))
    W(li("Damage at level 30 decreased by 40 (from 202-207 to 162-167)", br(202, 207, 162, 167)))
    W(li("Damage at level 1 unchanged (50-55)", t("MISC")))
    W(ul_close())
    W(facet_header("lycan_alpha_wolves"))
    W(ul_open())
    W(li("Summon Wolves: Hightail duration decreased from 8s to 6s", b(8, 6)))
    W(ul_close())
    W(ability("Summon Wolves", slug="lycan_summon_wolves"))
    W(ul_open())
    W(li("Magic Resistance rescaled from 40/50/60/70% to 45/50/55/60%", b([40, 50, 60, 70], [45, 50, 55, 60]), extra=inline_note("Level 5 and 6 wolves with Alpha Wolves facet have 60% magic resistance")))
    W(ul_close())

    # Magnus
    W(hero_header("Magnus"))
    W(ul_open())
    W(hero_stat_card())
    W(li("Base Damage increased by 21", bstat_h("Magnus", "AttackDamageMin", "7.37e", 21), extra=note_box(hero="Magnus", field="AttackDamageMin", before_patch="7.37e")))
    W(li("Damage at level 1 increased by 7 (from 48-56 to 55-63)", br(48, 56, 55, 63)))
    W(li("Intelligence gain increased from 1.6 to 2.1", b(1.6, 2.1)))
    W(li("Damage gain per level decreased from +4.7 to +3.2", b(4.7, 3.2)))
    W(li("Damage at level 30 decreased by 46 (from 214-222 to 168-176)", br(214, 222, 168, 176)))
    W(ul_close())
    W(facet_group("magnataur_reverse_polarity", "magnataur_reverse_reverse_polarity"))
    W(ul_open())
    W(li("Removed", t("DEL"), extra=inline_note("Reverse Polarity remains as Magnus' default ultimate")))
    W(ul_close())
    W(new_facet("magnataur_diminishing_return", desc=[
        "Number of times +2 All Attributes can be skilled decreased from 7 to 6" + " " + b(7, 6),
        "Increases the max level of Shockwave to 5",
        "Shockwave: Level 5 makes the shockwave return once it reaches its max distance, traveling 200 units further and dealing 50% of ability damage on its way back",
    ]))
    W(new_facet("magnataur_eternal_empowerment", desc=[
        "Empower: Ability is always enabled on Magnus. Every one of his subsequent attacks increases his self bonus by 2/3/4/5% up to a max of 10/15/20/25%. Duration: 10s. Each stack refreshes the duration. Bonus per hit and Max bonus scale with the level of Empower",
    ]))
    W(ability("Shockwave", slug="magnataur_shockwave"))
    W(ul_open())
    W(li("Mana Cost increased from 75 to 85/90/95/100", b(75, [85, 90, 95, 100], l=True)))
    W(li("No longer upgraded with Aghanim's Shard", t("DEL"), extra=inline_note("Effect moved to a new Facet")))
    W(ul_close())
    W(ability("Skewer", slug="magnataur_skewer"))
    W(ul_open())
    W(li("Now deals 6/9/12/15% of the distance traveled as damage", t("NEW")))
    W(li("Aghanim's Shard: Increases Skewer range by 275 and deals and additional 30 damage per tree hit and 125 damage for cliff hit", t("NEW")))
    W(li("No longer deals damage per tree/cliff hit by default", t("DEL")))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 10 Talent +0.75s Shockwave Slow Duration replaced with +1.25s Skewer Slow Duration", t("SWAP")))
    W(li("Level 10 Talent +10s Empower Duration replaced with +1.5 Mana Regen", t("SWAP")))
    W(ul_close())

    # Marci
    W(hero_header("Marci"))
    W(ul_open())
    W(hero_stat_card())
    W(li("Base Damage increased by 22-20", bstat_h("Marci", "AttackDamageMin", "7.37e", 22), extra=note_box(hero="Marci", field="AttackDamageMin", before_patch="7.37e")))
    W(li("Damage at level 1 increased from 50-56 to 56-60", br(50, 56, 56, 60)))
    W(li("Intelligence gain increased from 1.5 to 1.9", b(1.5, 1.9)))
    W(li("Damage gain per level decreased from +4.4 to +3.0", b(4.4, 3)))
    W(li("Damage at level 30 decreased by 44-46 (from 207-213 to 163-167)", br(207, 213, 163, 167)))
    W(ul_close())
    W(facet_group("marci_sidekick", "marci_bodyguard"))
    W(ul_open())
    W(li("Removed", t("DEL"), extra=inline_note("Bodyguard remains as Marci's default basic ability")))
    W(ul_close())
    W(new_facet("marci_buddy_system", desc=[
        "Bodyguard: While bodyguarded, Marci and her partner share 100% of health healed by this ability with each other",
    ]))
    W(new_facet("marci_pickmeup", desc=[
        "Rebound: Adds an alt-cast, which allows Marci to bring the target ally with her to her final destination. The ally deals 25% of the Rebound damage to enemies on landing. Won't affect Rooted or Leashed allies",
    ]))
    W(new_facet("marci_fleeting_fury", desc=[
        "Rebound: If Marci has Unleash leveled, after landing from Rebound, Marci gains a short Fury combo. If Unleash is already active, its duration is instead extended by 3s. This combo has 3 hits instead of 5 and Aghanim's Scepter doesn't apply silence to it",
    ]))
    W(ability_change(
        summary="Innate reworked.",
        tag="rework",
        old=dict(name="Special Delivery", slug="marci_special_delivery", desc=game_ability_desc("marci_special_delivery", "7.37e")),
        new=dict(name="Special Delivery", slug="marci_special_delivery", innate=True, desc=game_ability_desc("marci_special_delivery", "7.38")),
    ))
    W(ul_open())
    W(li("Now has an active component. Marci whistles and instantly teleports her courier to her. Cooldown: 240s. Cast point: 1s", t("NEW"), covered=True))
    W(ul_close())
    W(ability("Rebound", slug="marci_companion_run"))
    W(ul_open())
    W(li("Mana Cost increased from 70/80/90/100 to 75/90/105/120", b([70, 80, 90, 100], [75, 90, 105, 120], l=True)))
    W(li("Ally Bonus Movement Speed decreased from 25/30/35/40% to 15/20/25/30%", b([25, 30, 35, 40], [15, 20, 25, 30])))
    W(li("Aghanim's Shard no longer decreases cooldown", t("DEL")))
    W(li("Aghanim's Shard now increases damage by 20% (from 80/160/240/320 to 96/192/288/384)", t("NEW")))
    W(ul_close())
    W(ability("Bodyguard", slug="marci_bodyguard"))
    W(ul_open())
    W(li("Now provides the selected ally with 75% of the lifesteal and damage bonus", t("NEW")))
    W(li("No longer provides bonus armor", t("DEL")))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 10 Talent +100 Rebound Cast/Jump Range replaced with +75 Rebound Landing Radius", t("SWAP")))
    W(li("Level 10 Talent +10% Sidekick/Bodyguard Lifesteal replaced with +1.5s Dispose Slow Duration", t("SWAP")))
    W(ul_close())

    # Mars
    W(hero_header("Mars"))
    W(facet_header("mars_victory_feast"))
    W(ul_open())
    W(li("Arena Of Blood: Now provides 50% of the bonuses to all allies that are in the arena when an enemy dies inside of it", t("NEW")))
    W(ul_close())
    W(ability("Dauntless", slug="mars_dauntless"))
    W(ul_open())
    W(li("Radius decreased from 2000 to 900", b(2000, 900)))
    W(li("HP Regen per Extra Enemy increased from 30% to 50%", b(30, 50)))
    W(li("Now affects only Mars himself", t("REWORK")))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 10 Talent +10/5% Bulwark Front/Side Damage Reduction replaced with +10% Dauntless Regen Per Enemy", t("SWAP")))
    W(ul_close())

    # Medusa
    W(hero_header("Medusa"))
    W(new_facet("medusa_undulation", desc=[
        "Base movement speed increased from 275 to 310" + " " + b(275, 310),
        "Medusa's movement speed is fixed and is unaffected by most effects" + " " + inline_note("The only two exceptions are Stone Gaze, which increases movement speed to fixed 465 for the duration, and bonus from going downstream"),
    ]))
    W(ability("Split Shot", slug="medusa_split_shot"))
    W(ul_open())
    W(li("Aghanim's Scepter: Allows on-hit effects to apply to the secondary attacks from Split Shot and increases target count by 1", t("NEW")))
    W(ul_close())
    W(ability("Mystic Snake", slug="medusa_mystic_snake"))
    W(ul_open())
    W(li("No longer upgraded with Aghanim's Scepter", t("DEL")))
    W(ul_close())
    W(ability("Cold Blooded", slug="medusa_cold_blooded"))
    W(ul_open())
    W(li("The single-target Mystic Snake now always turns the enemy into stone for 1s", t("NEW")))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 10 Talent +40 Mystic Snake Damage replaced with +20% Gorgon's Grasp Radius", t("SWAP")))
    W(li("Level 25 Talent Split Shot Uses Modifiers replaced with +40 Intelligence", t("SWAP")))
    W(ul_close())

    # Meepo
    W(hero_header("Meepo"))
    W(facet_header("meepo_pack_rat"))
    W(ul_open())
    W(li("Removed", t("DEL")))
    W(ul_close())
    W(facet_header("meepo_more_meepo"))
    W(ul_open())
    W(li("Number of times +2 All Attributes can be skilled decreased from 7 to 6", b(7, 6)))
    W(ul_close())
    W(new_facet("meepo_codependent", desc=[
        "Divided We Stand: All Meepos have a stackable aura that increases nearby Meepos' attack speed by 7% and armor by 2. Radius: 600",
    ]))
    W(ability("Sticky Fingers", slug="meepo_sticky_fingers", innate=True))
    W(ul_open())
    W(li("Updated to the new Neutral crafting system. Increases selection of Artifacts and Enchantments from 4 to 5", b(4, 5)))
    W(ul_close())

    # Mirana
    W(hero_header("Mirana"))
    W(ul_open())
    W(hero_stat_card())
    W(li(attr_change("Universal", "Agility"), t("REWORK")))
    W(li("Base Damage increased by 24-26", bstat_h("Mirana", "AttackDamageMin", "7.37e", 24), extra=note_box(hero="Mirana", field="AttackDamageMin", before_patch="7.37e")))
    W(li("Base Strength increased from 18 to 20", b(18, 20)))
    W(li("Damage at level 1 increased from 44-48 to 48-54", br(44, 48, 48, 54)))
    W(li("Strength gain increased from 1.9 to 2.2", b(1.9, 2.2)))
    W(li("Agility gain increased from 2.5 to 3.1", b(2.5, 3.1)))
    W(li("Intelligence gain increased from 1.4 to 1.9", b(1.4, 1.9)))
    W(li("Damage gain per level decreased from +4.1 to +3.1", b(4.1, 3.1)))
    W(li("Damage at level 30 decreased by 40-38 (from 191-195 to 151-157)", br(191, 195, 151, 157)))
    W(ul_close())
    W(facet_group("mirana_moonlight", "mirana_sunlight"))
    W(ul_open())
    W(li("Removed", t("DEL"), extra=inline_note("Moonlight Shadow remains as Mirana's default ultimate")))
    W(ul_close())
    W(new_facet("mirana_starstruck", desc=[
        "Starstorm: Starstorm's second meteor deals more damage and blinds the target. Second Meteor Damage: 100%. Blind Miss Rate: 60%. Blind Duration: 3.5/4/4.5/5s" + " " + inline_note("Does not apply to the second Starstorm created by Sacred Arrow with Aghanim's Scepter"),
    ]))
    W(new_facet("mirana_leaps_and_bounds", desc=[
        "Leap: Upon landing, Leap roots targets in a 250 radius around Mirana for 1.1/1.4/1.7/2s",
    ]))
    W(ability("Selemene's Faithful", slug="mirana_selemenes_faithful", innate=True))
    W(ul_open())
    W(li("Healing Lotus Effectiveness increased from 20% to 50%", b(20, 50)))
    W(ul_close())
    W(ability("Starstorm", slug="mirana_starfall"))
    W(ul_open())
    W(li("Second Meteor Damage decreased from 80% to 60%", b(80, 60)))
    W(ul_close())
    W(ability("Leap", slug="mirana_leap"))
    W(ul_open())
    W(li("Aghanim's Shard reworked: No longer increases distance. No longer creates a damaging wave. Now grants +1 Leap charge. Attacks during the Leap buff critically strike for 150% damage", t("REWORK")))
    W(li("Movement Bonus decreased from 8/16/24/32% to 6/12/18/24%", b([8, 16, 24, 32], [6, 12, 18, 24])))
    W(ul_close())
    W(ability("Moonlight Shadow", slug="mirana_invis"))
    W(ul_open())
    W(li("Now also increases Mirana's outgoing damage by 9/12/15% for the duration", t("NEW")))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 10 Talent -2s Sacred Arrow Cooldown replaced with -2s Starstorm Cooldown", t("SWAP")))
    W(li("Level 20 Talent +20% Critical Strike (200%) replaced with +35 Base Damage", t("SWAP")))
    W(ul_close())

    # Monkey King
    W(hero_header("Monkey King"))
    W(facet_change("monkey_king_simian_stride",
        old_desc=["Tree Dance has no cooldown while Monkey King is above 95% health"],
        new_desc=["Increases the max level of Tree Dance to 5. Level 5 reduces Tree Dance cooldown to zero",
                  "Number of times +2 All Attributes can be skilled decreased from 7 to 6 " + b(7, 6)],
        old_ability="monkey_king_tree_dance",
        new_ability="monkey_king_tree_dance"))
    W(ability("Mischief", slug="monkey_king_mischief"))
    W(ul_open())
    W(li("Now scales with Wukong's Command", t("REWORK")))
    W(li("Cooldown rescaled from 15s to 24/20/16/12s", b(15, [24, 20, 16, 12], l=True)))
    W(li("Bonus Move Speed rescaled from 10% to 6/9/12/15%", b(10, [6, 9, 12, 15])))
    W(ul_close())
    W(ability("Jingu Mastery", slug="monkey_king_jingu_mastery"))
    W(ul_open())
    W(li("Now follows global Lifesteal rules (as a result, gained 40% creep penalty)", t("NERF")))
    W(ul_close())

    # Morphling
    W(hero_header("Morphling"))
    W(facet_header("morphling_agi"))
    W(ul_open())
    W(li("Waveform: Now attacks all targets it goes through with 50% of Morphling's Attack Damage. Does not apply on-hit effects", t("REWORK")))
    W(li("Adaptive Strike: No longer knocks back enemies (moved to base spell)", t("REWORK")))
    W(ul_close())
    W(facet_change("morphling_str",
        old_desc=["Hero's Primary Attribute is Strength", "Morphling's Agility to Strength ratio affects his Cooldown speed: up to 60% faster at 175% Agility/Strength ratio, regular speed at 50%. Doesn't affect items. Replicated abilities are also affected"],
        new_desc=["Changes Morphling's Primary Attribute to Strength. Morphling gains +1% Spell Amp per 4 Agility. Spell Amplification effect is breakable",
                  "Adaptive Strike: Stuns enemy target for 0.5-2.4s depending on Morphling's Strength. Has the same rules as a knockback effect" + " " + inline_note("Maximum effect is reached when Morphling's Strength is 50% higher than his Agility")]))
    W(ability("Accumulation", slug="morphling_accumulation", innate=True))
    W(ul_open())
    W(li("Now Talent Tree's All Attribute bonus provides an additional +3 to Morphling's primary attribute", t("NEW")))
    W(li("No longer grants +100% bonus stats from the Talent Tree's All Attribute bonus", t("DEL")))
    W(ul_close())
    W(ability("Waveform", slug="morphling_waveform"))
    W(ul_open())
    W(li("No longer attacks enemies by default", t("DEL")))
    W(ul_close())
    W(ability("Adaptive Strike", slug="morphling_adaptive_strike_agi"))
    W(ul_open())
    W(li("Removed Adaptive Strike (Strength) ability as it is merged with an Agility one", t("DEL")))
    W(li("Now knocks back enemies by default", t("NEW"), extra=inline_note("Distance is between 50-350 units, based on Morphling's Strength. Maximum effect is reached when Morphling's Strength is 50% higher than his Agility")))
    W(li('Cooldown decreased from <span class="wrong-word">19/16/13</span>/10s to 17/14/11/8s', b([16, 14, 12, 10], [17, 14, 11, 8], l=True),
         extra=note_box('This change is wrongly stated. The real change is 16/14/12/10s &rarr; 17/14/11/8s')))
    W(li("Base damage rescaled from 55/65/75/85 to 25/50/75/100", b([55, 65, 75, 85], [25, 50, 75, 100])))
    W(li("Merged both abilities into one", t("REWORK")))
    W(li("No longer stuns enemies by default", t("DEL")))
    W(ul_close())
    W(ability_group(("Attribute Shift (Agility Gain)", "morphling_morph_agi"), ("Attribute Shift (Strength Gain)", "morphling_morph_str")))
    W(ul_open())
    W(li("Mana Cost rescaled from 5/10/15/20 to 10", b([5, 10, 15, 20], 10, l=True)))
    W(ul_close())
    W(ability("Morph", slug="morphling_replicate"))
    W(ul_open())
    W(li("Morphling now keeps his attributes while Morphed", t("NEW")))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 10 Talent +250 Waveform Range replaced with +12s Morph Duration", t("SWAP")))
    W(li("Level 15 Talent +15 Agility replaced with +75 Attack Range", t("SWAP")))
    W(li("Level 15 Talent +16s Morph Duration replaced with +250 Waveform Range", t("SWAP")))
    W(li("Level 20 Talent +1s Adaptive Strike Stun Duration replaced with +20 Agility", t("SWAP")))
    W(li("Level 20 Talent +75% Waveform Attack Damage and Applies On Hit effects replaced with -3s Adaptive Strike Cooldown", t("SWAP")))
    W(ul_close())

    # Muerta
    W(hero_header("Muerta"))
    W(ul_open())
    W(li("Base Intelligence decreased from 24 to 23", b(24, 23)))
    W(li("Intelligence gain increased from 3.3 to 3.4", b(3.3, 3.4)))
    W(ul_close())
    W(ability("Parting Shot", slug="muerta_parting_shot"))
    W(ul_open())
    W(li("Removed", t("DEL")))
    W(ul_close())
    W(ability("Dead Shot", slug="muerta_dead_shot"))
    W(ul_open())
    W(li("Aghanim's Scepter: Increases damage by 125. Dead Shot AoE expands after it ricochets and pierces through enemy heroes as it fears them", t("NEW")))
    W(ul_close())
    W(ability("Gunslinger", slug="muerta_gunslinger"))
    W(ul_open())
    W(li("Secondary shot chance decreased from 26/34/42/50% to 18/27/36/45%", b([26, 34, 42, 50], [18, 27, 36, 45])))
    W(li("Secondary shot now prioritizes heroes, then non-hero units, then buildings", t("NEW")))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 10 Talent +1.5% Max HP Regen while inside The Calling replaced with +150 Health", t("SWAP")))
    W(li("Level 15 Talent +80 Dead Shot Damage replaced with +3% Max HP Regen while inside The Calling", t("SWAP")))
    W(li("Level 10 Talent Dead Shot Cast Range decreased from +350 to +300", b(350, 300)))
    W(ul_close())

    # Naga Siren
    W(hero_header("Naga Siren"))
    W(ability("Eelskin", slug="naga_siren_eelskin"))
    W(ul_open())
    W(li("Bonus Evasion per other Naga increased from 6% to 8%", b(6, 8)))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 10 Talent -2s Ensnare Cooldown replaced with +100 Reel In Pull Speed", t("SWAP")))
    W(ul_close())

    # Nature's Prophet
    W(hero_header("Nature's Prophet"))
    W(ul_open())
    W(hero_stat_card())
    W(li(attr_change("Intelligence", "Universal"), t("REWORK")))
    W(li("Base Damage decreased by 2", bstat_h("Nature's Prophet", "AttackDamageMin", "7.37e", -2), extra=note_box(hero="Nature's Prophet", field="AttackDamageMin", before_patch="7.37e")))
    W(li("Damage gain per level increased from +3.5 to +4.2", b(3.5, 4.2)))
    W(li("Damage at level 30 increased by 25 (from 155-165 to 180-190)", br(155, 165, 180, 190)))
    W(li("Damage at level 1 unchanged (40-50)", t("MISC")))
    W(ul_close())
    W(facet_header("furion_soothing_saplings"))
    W(ul_open())
    W(li("Sprout: Allied Tangos provide double the heal duration when consuming a tree created by Sprout, similar to when targeting Iron Branch trees", t("NEW")))
    W(ul_close())
    W(facet_header("furion_ironwood_treant"))
    W(ul_open())
    W(li("Spirit of the Forest: Treant Multiplier rescaled from x2/x3/x4/x5/x6 to x4", b([2, 3, 4, 5, 6], 4)))
    W(ul_close())
    W(ability("Spirit of the Forest", slug="furion_spirit_of_the_forest"))
    W(ul_open())
    W(li("Now scales with Wrath of Nature instead of Nature's Call", t("REWORK")))
    W(li("Bonus damage per tree rescaled from 2/3/4/5/6% to 4%", b([2, 3, 4, 5, 6], 4)))
    W(li("Radius increased from 300 to 300/400/500/600", b(300, [300, 400, 500, 600])))
    W(ul_close())

    # Necrophos
    W(hero_header("Necrophos"))
    W(facet_header("necrolyte_rapid_decay"))
    W(ul_open())
    W(li("Ghost Shroud: Now also makes enemies have their restoration amplification decreased by the same value as Necrophos' gain", t("NEW"), extra=inline_note("Restoration Amp: 45/55/65/75%. Can be increased by 15% with level 20 talent")))
    W(ul_close())
    W(ability("Ghost Shroud", slug="necrolyte_ghost_shroud"))
    W(ul_open())
    W(li("Restoration Amplification now also applies to Lifesteal and Spell Lifesteal", t("NEW")))
    W(ul_close())
    W(ability("Heartstopper Aura", slug="necrolyte_heartstopper_aura"))
    W(ul_open())
    W(li("Radius decreased from 800 to 700", b(800, 700)))
    W(li("Health Decay rescaled from 0.6/1.2/1.8/2.4% to 0.8/1.3/1.8/2.3%", b([0.6, 1.2, 1.8, 2.4], [0.8, 1.3, 1.8, 2.3])))
    W(ul_close())

    # Night Stalker
    W(hero_header("Night Stalker"))
    W(facet_header("night_stalker_blinding_void"))
    W(ul_open())
    W(li("Removed", t("DEL")))
    W(ul_close())
    W(facet_header("night_stalker_dayswap"))
    W(ul_open())
    W(li("Changes Roshan's first move to the Top Pit to be at 20 minutes instead of 15 minutes.", t("REWORK")))
    W(li("Hunter in the Night: Is now granted for free on level 1. Max level is increased to 5", t("BUFF")))
    # the free level 1 shifts every value one level up: compared by skill points spent (0 points = the free
    # level), not level by level — zip compared 22 with 16 and read a nerf (audit 2026-10-05)
    W(li("Hunter in the Night: Move Speed rescaled from 22/28/34/40% to 16/22/28/34/40%", b([0, 22, 28, 34, 40], [16, 22, 28, 34, 40]),
         extra=inline_note("By skill points spent: the free level adds 16% before the first point, the rest is unchanged")))
    W(li("Hunter in the Night: Attack Speed rescaled from 20/40/60/80 to 15/35/55/75/95", b([0, 20, 40, 60, 80], [15, 35, 55, 75, 95]),
         extra=inline_note("By skill points spent: the free level adds 15 before the first point, and every level is 15 higher")))
    W(ul_close())
    W(new_facet("night_stalker_voidbringer", desc=[
        "Number of times +2 All Attributes can be skilled decreased from 7 to 6" + " " + b(7, 6),
        "Increases the max level of Void to 5",
        "Void: Level 5 deals 400 damage, has 4s Night Duration, and becomes a Point Target ability with 300 AoE during the night",
    ]))
    W(ability("Void", slug="night_stalker_void"))
    W(ul_open())
    W(li("No longer reduces vision", t("DEL")))
    W(li("Night Duration decreased from 2.5/3/3.5/4s to 2.0/2.5/3/3.5s", b([2.5, 3, 3.5, 4], [2, 2.5, 3, 3.5]), extra=inline_note("With Voidbringer facet rescaled from 2.5/3/3.5/4s to 2/2.5/3/3.5/4s — " + b([2.5, 3, 3.5, 4], [2, 2.5, 3, 3.5, 4]))))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 10 Talent +80 Void Damage replaced with -1s Void Cooldown", t("SWAP")))
    W(li("Level 15 Talent Hunter in the Night Status Resistance decreased from +35% to +30%", b(35, 30)))
    W(li("Level 25 Talent Dark Ascension Cooldown Reduction decreased from 50s to 40s", b(50, 40)))
    W(ul_close())

    # Nyx Assassin
    W(hero_header("Nyx Assassin"))
    W(ul_open())
    W(hero_stat_card())
    W(li("Base Damage increased by 14", bstat_h("Nyx Assassin", "AttackDamageMin", "7.37e", 14), extra=note_box(hero="Nyx Assassin", field="AttackDamageMin", before_patch="7.37e")))
    W(li("Strength gain increased from 2.5 to 2.7", b(2.5, 2.7)))
    W(li("Agility gain increased from 2.3 to 2.9", b(2.3, 2.9)))
    W(li("Intelligence gain increased from 2.5 to 2.6", b(2.5, 2.6)))
    W(li("Damage gain per level decreased from +5.1 to +3.7", b(5.1, 3.7)))
    W(li("Damage at level 30 decreased by 52 (from 228-232 to 176-180)", br(228, 232, 176, 180)))
    W(li("Damage at level 1 unchanged (51-55)", t("MISC")))
    W(ul_close())
    W(facet_change("nyx_assassin_burn_mana",
        old_desc=["Nyx Assassin's ability damage burns 15% of the current mana of affected enemies"],
        new_desc=["Mind Flare: Burns 16/19/22/25% of the target's max mana"],
        new_ability="nyx_assassin_jolt"))
    W(ability("Impale", slug="nyx_assassin_impale"))
    W(ul_open())
    W(li("Cooldown decreased from 18/16/14/12s to 17/15/13/11s", b([18, 16, 14, 12], [17, 15, 13, 11], l=True)))
    W(li("Mana Cost decreased from 100/110/120/130 to 90/100/110/120", b([100, 110, 120, 130], [90, 100, 110, 120], l=True)))
    W(ul_close())
    W(ability("Mind Flare", slug="nyx_assassin_jolt"))
    W(ul_open())
    W(li("Max Mana as Damage increased from 20/25/30/35% to 25/30/35/40%", b([20, 25, 30, 35], [25, 30, 35, 40])))
    W(li("Bonus Damage decreased from 25% to 20%", b(25, 20)))
    W(li("No longer instantly kills creeps", t("DEL")))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 10 Talent +40 Vendetta Damage replaced with +25% Spiked Carapace Damage Reflect", t("SWAP")))
    W(li("Level 15 Talent +0.5s Spiked Carapace Reflect Duration replaced with +50 Vendetta Damage", t("SWAP")))
    W(ul_close())

    # Ogre Magi
    W(hero_header("Ogre Magi"))
    W(ability("Bloodlust", slug="ogre_magi_bloodlust"))
    W(ul_open())
    W(li("Bonus Move Speed decreased from 7/9/11/13% to 6/8/10/12%", b([7, 9, 11, 13], [6, 8, 10, 12])))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 10 Talent Ignite DPS decreased from +15 to +12", b(15, 12)))
    W(li("Level 25 Talent Fireblast Damage decreased from +240 to +220", b(240, 220)))
    W(ul_close())

    # Omniknight
    W(hero_header("Omniknight"))
    W(ability("Guardian Angel", slug="omniknight_guardian_angel"))
    W(ul_open())
    W(li("Aghanim's Scepter HP Regen/Heal Amp increased from +100% to +150%", b(100, 150)))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 15 Talent Repel Strength/HP Regen per Debuff increased from +3 to +5", b(3, 5)))
    W(ul_close())

    # Oracle
    W(hero_header("Oracle"))
    W(ul_open())
    W(li("Intelligence gain decreased from 3.8 to 3.6", b(3.8, 3.6)))
    W(ul_close())
    W(facet_header("oracle_facet_dmg"))
    W(ul_open())
    W(li_formula("Spell Amplification per level increased", "0.75% per level", "1% per level", lambda L: 0.75 * L, lambda L: 1.0 * L, value_fmt="{:g}%"))
    W(ul_close())
    W(ability("False Promise", slug="oracle_false_promise"))
    W(ul_open())
    W(li("Aghanim's Scepter bonus spell damage increased from +25% to +30%", b(25, 30)))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 15 Talent Fortune's End Heals/Damages for Per Effect Dispelled increased +60 to +80", b(60, 80)))
    W(ul_close())

    # Outworld Destroyer
    W(hero_header("Outworld Destroyer"))
    W(facet_header("obsidian_destroyer_obsidian_decimator"))
    W(ul_open())
    W(li("Essence Flux: Max Mana Increase on proc increased from 4% to 5%", b(4, 5)))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 10 Talent +200 Health replaced with +100 Astral Imprisonment Cast Range", t("SWAP")))
    W(li("Level 15 Talent +125 Astral Imprisonment Cast Range replaced with +8% Astral Imprisonment Mana Capacity Steal", t("SWAP")))
    W(li("Level 20 Talent +20% Spell Lifesteal replaced with +450 Health", t("SWAP")))
    W(li("Level 15 Talent Current Mana as Movement Speed decreased from +1.5% to +1%", b(1.5, 1)))
    W(ul_close())

    # Pangolier
    W(hero_header("Pangolier"))
    W(ul_open())
    W(hero_stat_card())
    W(li("Base Damage increased by 20", bstat_h("Pangolier", "AttackDamageMin", "7.37e", 20), extra=note_box(hero="Pangolier", field="AttackDamageMin", before_patch="7.37e")))
    W(li("Damage at level 1 increased by 6 (from 45-51 to 51-57)", br(45, 51, 51, 57)))
    W(li("Agility gain increased from 2.8 to 3.2", b(2.8, 3.2)))
    W(li("Damage gain per level decreased from +5.4 to +3.6", b(5.4, 3.6)))
    W(li("Damage at level 30 decreased by 54 (from 230-236 to 176-182)", br(230, 236, 176, 182)))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 15 Talent +2s Rolling Thunder Duration replaced with +15% Attack Damage as Swashbuckle Damage", t("SWAP")))
    W(li("Level 20 Talent +15% Attack Damage as Swashbuckle Damage replaced with +2s Rolling Thunder Duration", t("SWAP")))
    W(li("Level 25 Talent Rolling Thunder Cooldown Reduction decreased from 16s to 15s", b(16, 15)))
    W(li("Level 25 Talent Swashbuckle Cooldown Reduction increased from 3s to 4s", b(3, 4)))
    W(ul_close())

    # Phantom Assassin
    W(hero_header("Phantom Assassin"))
    W(facet_header("phantom_assassin_veiled_one"))
    W(ul_open())
    W(li("Removed", t("DEL")))
    W(ul_close())
    W(facet_header("phantom_assassin_methodical"))
    W(ul_open())
    W(li("Coup de Grace: Critical Damage decreased from 325/450/575% to 300/400/500%", b([325, 450, 575], [300, 400, 500])))
    W(ul_close())
    W(new_facet("phantom_assassin_sweet_release", desc=[
        "Stifling Dagger: Whenever a dagger hits and does not kill an enemy, it leaves a stacking debuff that lasts for 6 seconds. When the debuffed unit dies, they launch one Stifling Dagger per stack at random enemies around the target, prioritizing heroes. These daggers have 50% damage and slow duration values",
        "Stifling Dagger: Stacks can't be dispelled and each new dagger refreshes the duration of all current stacks. Recast range equals Stifling Dagger's cast range centered around the debuffed enemy",
    ]))
    W(ability("Immaterial", slug="phantom_assassin_immaterial"))
    W(ul_open())
    W(li_formula("Bonus Evasion per level decreased", "1.5% per level", "1% per level", lambda L: 1.5 * L, lambda L: 1.0 * L, value_fmt="{:g}%"))
    W(ul_close())
    W(ability("Stifling Dagger", slug="phantom_assassin_stifling_dagger"))
    W(ul_open())
    W(li("Movement Slow Duration decreased from 2.2/2.8/3.4/4s to 2.1/2.4/2.7/3s", b([2.2, 2.8, 3.4, 4], [2.1, 2.4, 2.7, 3])))
    W(ul_close())
    W(ability("Blur", slug="phantom_assassin_blur"))
    W(ul_open())
    W(li("Now isn't removed on attack by default", t("BUFF")))
    W(ul_close())
    W(ability("Coup de Grace", slug="phantom_assassin_coup_de_grace"))
    W(ul_open())
    W(li("Critical Damage decreased from 200/325/450% to 200/300/400%", b([200, 325, 450], [200, 300, 400])))
    W(ul_close())
    W(ability("Fan of Knives", slug="phantom_assassin_fan_of_knives"))
    W(ul_open())
    W(li("Cooldown increased from 15s to 20s", b(15, 20, l=True)))
    W(li("Mana Cost increased from 50 to 80", b(50, 80, l=True)))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 15 Talent +200 Phantom Strike Cast Range replaced with +15% Stifling Dagger Damage", t("SWAP")))
    W(li("Level 20 Talent +20% Stifling Dagger Damage replaced with +200 Phantom Strike Cast Range", t("SWAP")))
    W(li("Level 10 Talent Stifling Dagger Cooldown Reduction decreased from 2s to 1.5s", b(2, 1.5)))
    W(ul_close())

    # Phantom Lancer
    W(hero_header("Phantom Lancer"))
    W(ul_open())
    W(li("Base Strength increased from 19 to 21", b(19, 21)))
    W(ul_close())
    W(facet_header("phantom_lancer_convergence"))
    W(ul_open())
    W(li("Removed", t("DEL")))
    W(ul_close())
    W(new_facet("phantom_lancer_lancelot", desc=[
        "Spirit Lance: Copies of Spirit Lance created by Phantom Lancer's illusions deal 25% of ability's damage. Lance copies don't deal any damage to the enemy they bounce on with Aghanim's Scepter",
    ]))
    W(ability("Spirit Lance", slug="phantom_lancer_spirit_lance"))
    W(ul_open())
    W(li("Aghanim's Scepter bounce count decreased from 2 to 1", b(2, 1)))
    W(li("Aghanim's Scepter Bonus Illusion Damage increased from 20% to 30%", b(20, 30)))
    W(ul_close())
    W(ability("Juxtapose", slug="phantom_lancer_juxtapose"))
    W(ul_open())
    W(li("Illusion Damage Taken decreased from 625% to 600%", b(625, 600, l=True)))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 10 Talent +35 Spirit Lance Damage replaced with +1.25s Spirit Lance Slow Duration", t("SWAP")))
    W(li("Level 25 Talent Illusory Armaments Damage increased from +15% to +20%", b(15, 20)))
    W(ul_close())

    # Phoenix
    W(hero_header("Phoenix"))
    W(ul_open())
    W(hero_stat_card())
    W(li(attr_change("Universal", "Strength"), t("REWORK")))
    W(li("Base Damage increased by 12", bstat_h("Phoenix", "AttackDamageMin", "7.37e", 12), extra=note_box(hero="Phoenix", field="AttackDamageMin", before_patch="7.37e")))
    W(li("Damage gain per level decreased from +4.6 to +3.3", b(4.6, 3.3)))
    W(li("Damage at level 30 decreased by 54 (from 207-217 to 153-163)", br(207, 217, 153, 163)))
    W(li("Damage at level 1 unchanged (44-54)", t("MISC")))
    W(ul_close())
    W(facet_header("phoenix_hotspot"))
    W(ul_open())
    W(li("Sun Ray: Now also applies 2x Blinding Sun stacks to targets near the end of the beam", t("NEW")))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 10 Talent +20 Icarus Dive Damage Per Second replaced with +0.5% Blinding Sun Miss Chance", t("SWAP")))
    W(ul_close())

    # Primal Beast
    W(hero_header("Primal Beast"))
    W(facet_header("primal_beast_romp_n_stomp"))
    W(ul_open())
    W(li("Removed", t("DEL")))
    W(ul_close())
    W(new_facet("primal_beast_provoke_the_beast", desc=[
        "Uproar: In addition to stacks from hero damage, Primal Beast also gains 2 Uproar stacks upon being stunned, hexed, taunted, feared, or rooted" + " " + inline_note("Allied and self-applied debuffs like from " + mech_example("Mask of Madness") + " or " + mech_example("Pig Pole") + " don't count"),
    ]))
    W(facet_header("primal_beast_ferocity"))
    W(ul_open())
    W(li("Pulverize: AoE bonus is now granted at the start of each slam instead of the end", t("BUFF"), extra=inline_note("This means AoE bonus affects every hit, including the first one")))
    W(li("Pulverize: Bonus AoE per hit increased from 20% to 25%", b(20, 25)))
    W(li("Pulverize: Bonus AoE duration increased from 10s to 20s", b(10, 20)))
    W(ul_close())
    W(ability("Onslaught", slug="primal_beast_onslaught"))
    W(ul_open())
    W(li("Knockback radius and distance are no longer affected by AoE increase", t("DEL")))
    W(ul_close())
    W(ability("Uproar", slug="primal_beast_uproar"))
    W(ul_open())
    W(li("Slow per stack rescaled from 5/6/7/8% to 4/6/8/10%", b([5, 6, 7, 8], [4, 6, 8, 10])))
    W(li("No longer passively grants base damage", t("DEL")))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 10 Talent +80 Onslaught Damage replaced with +20 Damage", t("SWAP")))
    W(ul_close())

    # Puck
    W(hero_header("Puck"))
    W(ability("Puckish", slug="puck_puckish"))
    W(ul_open())
    W(li("Base health restored decreased from 15 to 10", b(15, 10)))
    W(li("Base mana restored decreased from 15 to 10", b(15, 10)))
    W(ul_close())
    W(ability("Dream Coil", slug="puck_dream_coil"))
    W(ul_open())
    W(li("Mana Cost increased from 100/150/200 to 125/175/225", b([100, 150, 200], [125, 175, 225], l=True)))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 15 Talent Dream Coil Cooldown Reduction increased from 10s to 15s", b(10, 15)))
    W(li("Level 25 Talent Waning Rift Radius/Max Distance increased from +300 to +350", b(300, 350)))
    W(ul_close())

    # Pudge
    W(hero_header("Pudge"))
    W(facet_header("pudge_flayers_hook"))
    W(ul_open())
    W(li("Removed", t("DEL")))
    W(ul_close())
    W(facet_header("pudge_fresh_meat"))
    W(ul_open())
    W(li("Dismember: Strength Increase increased from 1/3/5 to 2/4/6", b([1, 3, 5], [2, 4, 6])))
    W(ul_close())
    W(new_facet("pudge_rotten_core", desc=[
        "Rot: While Rot is active, Pudge gains 4/8/12/16% bonus attack damage every second, up to 20/40/60/80% max bonus attack damage after 5s. Once Rot is deactivated, damage bonus rapidly decays over 1s",
    ]))
    # Eject (Dismember's hidden sub-ability of the old Shard) has no row: Dismember's "Removed Aghanim's Shard." says it
    # (owner 2026-11-06; tools/patchgen/post_cards._removed_ability_home)
    W(ability("Meat Hook", slug="pudge_meat_hook"))
    W(ul_open())
    W(li("Aghanim's Shard: When Meat Hook hits an enemy, it deals 20% of the pulled distance as bonus damage. When Meat Hook hits an ally, Meat Hook's cooldown is reduced by 50%", t("NEW")))
    W(ul_close())
    W(ability("Dismember", slug="pudge_dismember"))
    W(ul_open())
    W(li("No longer upgraded with Aghanim's Shard", t("DEL")))
    W(ul_close())

    # Pugna
    W(hero_header("Pugna"))
    W(ability("Life Drain", slug="pugna_life_drain"))
    W(ul_open())
    W(li("Ally Drain/Heal per second increased from 120/210/300 to 150/250/350", b([120, 210, 300], [150, 250, 350]), extra=inline_note("Now matches Enemy Drain values")))
    W(li("No longer instantly kills enemy illusions", t("DEL")))
    W(li("No longer restores mana", t("DEL")))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 25 Talent Nether Ward Damage Per Mana increased from +1.75 to +1.9", b(1.75, 1.9)))
    W(li("Level 25 Talent Nether Blast Damage increased from +160 to +180", b(160, 180)))
    W(ul_close())

    # Queen of Pain
    W(hero_header("Queen of Pain"))
    W(facet_header("queenofpain_selfdmg"))
    W(ul_open())
    # damage_reflected_to_self is Masochist's self-damage cost (for +spell amp) -> more = NERF
    W(li("Outgoing Spell Damage Reflected increased from 21% to 27%", b(21, 27, l=True)))
    W(ul_close())
    W(facet_header("queenofpain_facet_bondage"))
    W(ul_open())
    W(li("Now is a facet that improves Succubus: also makes Spell Lifesteal apply to reflected Magical and Pure Damage", t("NEW"), extra=inline_note("Succubus will not provide lifesteal on reflected physical damage from spells")))
    W(ul_close())
    W(ability_change(
        summary="Now is an innate ability.",
        tag="rework",
        # the 7.37e tooltip names no numbers: spell_lifesteal 12, spell_lifesteal_close 18, close_radius 300, max_radius 800 of its KV
        old=dict(name="Succubus", slug="queenofpain_succubus", desc=[
            "Queen of Pain gains Spell Lifesteal that increases with proximity to her enemies. Lifesteal is at its maximum when the enemy is 300 units or closer to her and at its minimum when the enemy is 800 units or further from her. Minimum lifesteal: 12%. Maximum lifesteal: 18%."]),
        new=dict(name="Succubus", slug="queenofpain_succubus", innate=True, desc=[
            hl("All sources of Spell Lifesteal also apply to Pure Damage", "new") + ". Queen of Pain gains Spell Lifesteal that increases with proximity to her enemies. Lifesteal is at its maximum when the enemy is 300 units or closer to her and at its minimum when the enemy is 800 units or further from her. Minimum lifesteal: " + hl("2%", "nerf") + ". Maximum lifesteal: " + hl("14%", "nerf") + "."]),
        rows_first=lambda: [
            li("Now is an innate ability", t("REWORK"), covered=True),
            li("Now also makes all sources of Spell Lifesteal apply to Pure Damage", t("NEW"), covered=True),
            li("Spell Lifesteal decreased from 12-18% to 2-14%", br(12, 18, 2, 14), covered=True),
        ]))
    W(ability("Shadow Strike", slug="queenofpain_shadow_strike"))
    W(ul_open())
    W(li("Initial Damage increased from 30/60/90/120 to 50/80/110/140", b([30, 60, 90, 120], [50, 80, 110, 140])))
    W(li("Aghanim's Scepter no longer increases initial damage by 50", t("DEL")))
    W(ul_close())

    # Razor
    W(hero_header("Razor"))
    W(ability("Static Link", slug="razor_static_link"))
    W(ul_open())
    W(li("Aghanim's Shard no longer pulls Razor and his target closer together. Instead, slows the target's movement speed by 1x the amount of damage stolen while the link is active", t("REWORK")))
    W(ul_close())
    W(ability("Storm Surge", slug="razor_storm_surge"))
    W(ul_open())
    W(li("Strike Damage is now classified as reflection damage", t("REWORK")))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 10 Talent +30 Plasma Field Damage replaced with +0.75s Plasma Field Slow Duration", t("SWAP")))
    W(ul_close())

    # Riki
    W(hero_header("Riki"))
    W(facet_header("riki_contract_killer"))
    W(ul_open())
    W(li("Backstab: Hero Assist XP rescaled from 25/100/100/100 to 25/75/125/175", b([25, 100, 100, 100], [25, 75, 125, 175])))
    W(li("Backstab: Riki also gets 25/75/125/175 bonus experience for courier and ward kills", t("NEW")))
    W(ul_close())
    W(facet_header("riki_exterminator"))
    W(ul_open())
    W(li("Tricks of the Trade: When Riki kills a non-hero unit during Tricks of the Trade, the cooldown is reduced by 0.75s", t("NEW")))
    W(ul_close())
    W(ability("Smoke Screen", slug="riki_smoke_screen"))
    W(ul_open())
    W(li("No longer buffs allies", t("DEL"), extra=inline_note("Used to provide an evasion bonus against attacks from enemies that stand outside of the smoke cloud")))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 25 Talent -3s Tricks of the Trade Cooldown replaced with -1s Cloak and Dagger Fade Delay", t("SWAP")))
    W(ul_close())

    # Ringmaster
    W(hero_header("Ringmaster"))
    W(ul_open())
    W(li("Added to Captains Mode", t("NEW")))
    W(ul_close())
    W(facet_header("ringmaster_default"))
    W(ul_open())
    W(li("Removed", t("DEL")))
    W(ul_close())
    W(new_facet("ringmaster_carny_classics", desc=[
        "Dark Carnival Barker: Sets Dark Carnival Souvenirs to Funhouse Mirror, Strongman Tonic and Whoopee Cushion" + " " + inline_note("Same behavior as before"),
        "Funhouse Mirror: Made exclusive to Carny Classics Facet",
        "Strongman Tonic: Made exclusive to Carny Classics Facet",
        "Whoopee Cushion: Made exclusive to Carny Classics Facet",
    ]))
    W(new_facet("ringmaster_sideshow_secrets", desc=[
        "Dark Carnival Barker: Sets Dark Carnival Souvenirs to Crystal Ball, Unicycle and Weighted Pie",
        "Crystal Ball: Scans a targeted 450 area for 4 seconds. Indicates whether there are enemy heroes in that area for the duration. Reveals invisible units and wards in the scanned area, but does not provide vision. The reveal effect lingers for 1 second. Global Cast Range",
        "Unicycle: After a 0.5s preparation, Ringmaster mounts a speedy unicycle to ride around on for 10 seconds. Crashing into trees destroys them and slows the unicycle. Attacking, using abilities, taking damage, picking up runes, or crashing into units and other obstacles dismounts the rider" + " " + inline_note("Unicycle reaches up to 750 speed with turn rate degrading from 130 down to 90. Tree crash divides the current speed by 4. Issuing 'Hold' or 'Cancel' commands also dismounts Ringmaster"),
        "Weighted Pie: Tosses a pie into a target enemy, knocking them back and reducing their vision to 50. Vision recovers over 2 seconds and the target's allies won't provide their vision for them over the duration. The pie instantly kills any non-ancient creep. Cast Range: 750" + " " + inline_note("Push distance: 400, over 0.3s, 1400 projectile speed"),
    ]))

    # Rubick
    W(hero_header("Rubick"))
    W(facet_header("rubick_frugal_filch"))
    W(ul_open())
    W(li("Spell Steal: Stolen Mana Cost Reduction increased from 40/50/60% to 50/65/80%", b([40, 50, 60], [50, 65, 80])))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 10 Talent +12% Fade Bolt Damage Reduction replaced with +0.25% Might And Magus Damage/Resistance", t("SWAP")))
    W(li("Level 15 Talent Telekinesis Lift/Stun Duration increased from +0.4s to +0.5s", b(0.4, 0.5)))
    W(li("Level 20 Talent Telekinesis Cooldown Reduction increased from 4s to 5s", b(4, 5)))
    W(ul_close())

    # Sand King
    W(hero_header("Sand King"))
    W(ul_open())
    W(hero_stat_card())
    W(li("Damage at level 1 rescaled from 46-54 to 45-55", br(46, 54, 45, 55)))
    W(li("Base Damage increased by 12-14", bstat_h("Sand King", "AttackDamageMin", "7.37e", 12), extra=note_box(hero="Sand King", field="AttackDamageMin", before_patch="7.37e", extra_note="Damage spread increased from 8 to 10")))
    W(li("Base Strength increased from 21 to 22", b(21, 22)))
    W(li("Agility gain increased from 1.8 to 2.0", b(1.8, 2)))
    W(li("Intelligence gain increased from 1.8 to 2.0", b(1.8, 2)))
    W(li("Damage gain per level decreased from +4.1 to +2.8", b(4.1, 2.8)))
    W(li("Damage at level 30 decreased by 51-49 (from 196-204 to 145-155)", br(196, 204, 145, 155)))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 10 Talent +0.3s Burrowstrike Stun replaced with +100 Caustic Finale Radius", t("SWAP")))
    W(ul_close())

    # Shadow Demon
    W(hero_header("Shadow Demon"))
    W(ability("Shadow Poison", slug="shadow_demon_shadow_poison"))
    W(ul_open())
    W(li("Hit Damage decreased from 30/40/50/60 to 24/36/48/60", b([30, 40, 50, 60], [24, 36, 48, 60])))
    W(ul_close())
    W(ability("Demonic Purge", slug="shadow_demon_demonic_purge"))
    W(ul_open())
    W(li("Duration decreased from 6s to 5s", b(6, 5)))
    W(ul_close())
    # the old -> new card from the game files (owner 2026-10-26: "Demonic Cleanse в 7.38 надо сделать old>new
    # карточками", as Kinetic Fence 7.41): 7.37e shares Demonic Purge's 3 levels, 7.38 has one; the rows the card
    # shows stay hidden for the weights and the tag filters
    _dc_old, _dc_new = game_ability_pair("shadow_demon_demonic_cleanse", "7.38")
    W(ability_change(
        old=dict(name="Demonic Cleanse", slug="shadow_demon_demonic_cleanse", desc=_dc_old),
        new=dict(name="Demonic Cleanse", slug="shadow_demon_demonic_cleanse", desc=_dc_new),
        # the rework's caption says what goes with it (owner 2026-11-06: "No longer requires at least Level 1 Demonic Purge
        # to be castable и Ability reworked можно соединить под тегом rework"); the row stays hidden for the weights
        summary="Ability reworked. No longer requires at least Level 1 Demonic Purge to be castable.",
        tag="rework",
        rows_first=lambda: [
            li("Duration decreased from 6s to 5s", b(6, 5)),
            li("Cooldown decreased from 70/65/60s to 60s", b([70, 65, 60], 60, l=True)),
            li("Cleanse Heal rescaled from 300/450/600 to 450", b([300, 450, 600], 450), covered=True),
            li("Mana Cost decreased from 150/175/200 to 150", b([150, 175, 200], 150, l=True)),
            li("No longer requires at least Level 1 Demonic Purge to be castable", t("BUFF"), covered=True),
            li("No longer upgrades with levels of Demonic Purge", t("REWORK"), covered=True),
        ]))
    W(ul_open())
    W(li("No longer upgraded with Aghanim's Scepter", t("DEL")))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 20 Talent +150 Demonic Purge/Cleanse Damage/Heal replaced with +150 Demonic Purge Damage", t("SWAP")))
    W(li("Level 25 Talent -30s Demonic Purge Cooldown no longer affects Demonic Cleanse", t("DEL")))
    W(ul_close())

    # Shadow Fiend
    W(hero_header("Shadow Fiend"))
    W(facet_header("nevermore_shadowmire"))
    W(ul_open())
    W(li("Shadowraze: Movement speed slow per stack rescaled from 5/6/7/8% to 3/6/9/12%", b([5, 6, 7, 8], [3, 6, 9, 12])))
    W(li("Shadowraze: No longer slows attack speed", t("DEL")))
    W(ul_close())
    W(ability("Feast of Souls", slug="nevermore_frenzy"))
    W(ul_open())
    W(li("Mana Cost decreased from 75 to 60", b(75, 60, l=True)))
    W(li("Attack Speed Bonus rescaled from 30/50/70/90 to 40/55/70/85", b([30, 50, 70, 90], [40, 55, 70, 85])))
    W(li("Duration rescaled from 8s to 7.5/8/8.5/9s", b(8, [7.5, 8, 8.5, 9])))
    W(ul_close())

    # Shadow Shaman
    W(hero_header("Shadow Shaman"))
    W(facet_header("shadow_shaman_cluster_cluck"))
    W(ul_open())
    W(li("Removed", t("DEL")))
    W(ul_close())
    W(new_facet("shadow_shaman_voodoo_hands", desc=[
        "Grants Chicken Fingers ability",
        "Passive. Attacking an enemy hero transforms them into a chicken with 100 movement speed for 1s. Cooldown: 15s" + " " + inline_note("Cannot be toggled or manually cast. All Hex upgrades, including Level 15 Hex Breaks Talent also affect Chicken Fingers"),
    ]))
    W(ability("Fowl Play", slug="shadow_shaman_fowl_play"))
    W(ul_open())
    W(li("Aghanim's Shard: Increases damage reduction duration to 1.5s and adds a 0.1s invulnerability time before it. Upon triggering Fowl Play, 3 uncontrollable chicken illusions will spawn and try to confuse enemies. They exist for 3s and either stand still or run. Also allows Shadow Shaman to use items while transformed", t("NEW")))
    W(ul_close())
    W(ability("Shackles", slug="shadow_shaman_shackles"))
    W(ul_open())
    W(li("Aghanim's Scepter: Increases cast range from 450 to 600. Shackled units expel an Ether Shock every 0.9s that affects all enemies within 600 units for 100% of Ether Shock's damage value. Shackled units can't be damaged by this effect. Also allows it to be cast on both enemies and allies, including Serpent Wards. Allied units are not disabled and the shackle is broken if the ally travels further than 2000 units from Shadow Shaman", t("NEW")))
    W(li("No longer upgraded with Aghanim's Shard", t("DEL")))
    W(ul_close())
    W(ability("Mass Serpent Ward", slug="shadow_shaman_mass_serpent_ward"))
    W(ul_open())
    W(li("No longer upgraded with Aghanim's Scepter", t("DEL")))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 25 Talent +20% Wards Attack Damage replaced with +1 Ward Attack Targets", t("SWAP")))
    W(li("Level 25 Talent Ether Shock Damage decreased from +400 to +250", b(400, 250)))
    W(ul_close())

    # Silencer
    W(hero_header("Silencer"))
    W(ability_change(
        old=dict(name="Arcane Curse", slug="silencer_curse_of_the_silent", desc=[
            "Curses the target area, causing enemy heroes to take damage over time and slowing their movement speed. If a target casts a spell, they are silenced for a short period. The duration is paused as long as the target is silenced."]),
        new=dict(name="Arcane Curse", slug="silencer_curse_of_the_silent", desc=[
            "Curses the target area, dealing damage and causing enemy heroes to take damage over time and slowing their movement speed. Silenced enemies take 1.5x slow and damage. Anytime affected enemies cast a spell, the duration is increased. The duration is paused as long as the target is silenced " + inline_note("Returned to pre-7.36 behavior")
            + " " + hl("Duration can be decreased by Status Resistance or increased by Debuff Duration bonuses", "new") + ".",
            "Initial Damage: 20/40/60/80. Damage: 16/24/32/40. Radius: 350. Base Duration: 6s. Movement Slow: 16/19/22/25%. Penalty Duration: 2s. Silenced Multiplier: 1.5x",
            "Cast Range: 1000, Mana Cost: 120/130/140/150, Cooldown: 22/20/18/16s"]),
        summary="Ability reworked", tag="rework",
        rows_first=lambda: [
            li("Compared to previous iterations, ability duration can now be decreased by Status Resistance or increased by Debuff Duration bonuses", t("NEW"),
               covered=True),                    # highlighted in the card above
        ]))
    W(ability("Glaives of Wisdom", slug="silencer_glaives_of_wisdom"))
    W(ul_open())
    W(li("Int to Damage percentage increased from 20/40/60/80% to 35/50/65/80%", b([20, 40, 60, 80], [35, 50, 65, 80])))
    W(li("No longer silences enemies after attacking a target 4 times", t("DEL")))
    W(ul_close())
    W(ability_change(
        old=dict(name="Last Word", slug="silencer_last_word", desc=[
            "Enemies within 1200 range of Silencer are slowed and damaged every second for each Silence they have on them."]),
        new=dict(name="Last Word", slug="silencer_last_word", desc=[
            "Enchants a target, providing vision of them and causing them to be damaged and silenced if they cast a spell or if the enchantment timer expires. Deals extra damage based on the difference in intelligence between Silencer and the target " + inline_note("Returned to pre-7.36 behavior"),
            "Base Damage: 120/160/200/240. Int Difference Multiplier: 1/1.5/2/2.5x. Enemy Cast Timer: 4s. Silence Duration: 3/4/5/6s",
            "Cast Range: 900, Mana Cost: 100/105/110/115, Cooldown: 22/18/14/10s"]),
        summary="Ability reworked", tag="rework"))
    W(ability("Global Silence", slug="silencer_global_silence"))
    W(ul_open())
    W(li("Cooldown rescaled from 130/115/100s to 120s", b([130, 115, 100], 120, l=True)))
    W(li("No longer applies to couriers", t("DEL")))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 10 Talent +15 Arcane Curse Damage replaced with +0.5x Arcane Curse Penalty Multiplier", t("SWAP")))
    W(li("Level 20 Talent +35/5% Last Word Damage/Slow replaced with 250 AoE Last Word", t("SWAP")))
    W(ul_close())

    # Skywrath Mage
    W(hero_header("Skywrath Mage"))
    W(ability("Ruin and Restoration", slug="skywrath_mage_ruin_and_restoration", innate=True))
    W(ul_open())
    W(li("Spell Lifesteal rescaled from 20/30/40/50% to 25/30/35/40%", b([20, 30, 40, 50], [25, 30, 35, 40])))
    W(ul_close())
    W(ability("Arcane Bolt", slug="skywrath_mage_arcane_bolt"))
    W(ul_open())
    W(li("Base Damage decreased from 75/95/115/135 to 60/85/110/135", b([75, 95, 115, 135], [60, 85, 110, 135])))
    W(li("Mana Cost decreased from 95 to 85", b(95, 85, l=True)))
    W(li("Aghanim's Shard search range decreased from 700 to 500", b(700, 500)))
    W(ul_close())
    W(ability("Concussive Shot", slug="skywrath_mage_concussive_shot"))
    W(ul_open())
    W(li("Aghanim's Scepter search radius changed from 700 range around Skywrath Mage to 500 around the first target", t("REWORK"), extra=inline_note("This targeting rule was true for all other upgraded abilities, including Arcane Bolt. Descriptions updated to better reflect this")))
    W(li("No longer has a creep damage penalty", t("BUFF")))
    W(ul_close())
    W(ability("Ancient Seal", slug="skywrath_mage_ancient_seal"))
    W(ul_open())
    W(li("Aghanim's Scepter search range decreased from 700 to 500", b(700, 500)))
    W(ul_close())
    W(ability("Mystic Flare", slug="skywrath_mage_mystic_flare"))
    W(ul_open())
    W(li("Aghanim's Scepter search range decreased from 700 to 500", b(700, 500)))
    W(ul_close())

    # Slardar
    W(hero_header("Slardar"))
    W(facet_header("slardar_leg_day"))
    W(ul_open())
    W(li("Guardian Sprint: Speed Burst Duration increased from 2s to 2.5s", b(2, 2.5)))
    W(ul_close())
    W(facet_header("slardar_brineguard"))
    W(ul_open())
    W(li("Corrosive Haze: Armor transfer increased from 40% to 50%", b(40, 50)))
    W(ul_close())
    W(ability("Seaborn Sentinel", slug="slardar_seaborn_sentinel"))
    W(ul_open())
    W(li("HP Regen increased from 2/4/6/8 to 2.5/5/7.5/10", b([2, 4, 6, 8], [2.5, 5, 7.5, 10])))
    W(li("HP Regen with Aghanim's Scepter increased from 24/26/28/30 to 24.5/27/29.5/32", b([24, 26, 28, 30], [24.5, 27, 29.5, 32])))
    W(ul_close())
    W(ability("Guardian Sprint", slug="slardar_sprint"))
    W(ul_open())
    W(li("Bonus Move Speed decreased from 10/20/30/40% to 10/18/26/34%", b([10, 20, 30, 40], [10, 18, 26, 34])))
    W(ul_close())
    W(ability("Slithereen Crush", slug="slardar_slithereen_crush"))
    W(ul_open())
    W(li("Aghanim's Scepter bonus puddle radius rescaled from flat +300 to +80%", b(550, 450), extra=inline_note("Total puddle radius decreased from 550 to 450")))
    W(ul_close())
    W(ability("Bash of the Deep", slug="slardar_bash"))
    W(ul_open())
    W(li("No longer deals bonus damage to creeps", t("DEL")))
    W(ul_close())
    W(ability("Corrosive Haze", slug="slardar_amplify_damage"))
    W(ul_open())
    W(li("Aghanim's Scepter: Increases trail duration by 5s and trail radius by 80% (from 100 to 180)", t("NEW")))
    W(li("Trail duration decreased from 8s to 7s", b(8, 7), extra=inline_note("Now matches Slithereen Crush's Puddle Duration")))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 10 Talent -2s Guardian Sprint Cooldown replaced with +2s Guardian Sprint Duration", t("SWAP")))
    W(li("Level 10 Talent +0.2s Slithereen Crush Stun Duration replaced with +12 Seaborn Sentinel Bonus Damage", t("SWAP")))
    W(ul_close())

    # Slark
    W(hero_header("Slark"))
    W(facet_header("slark_dark_reef_renegade"))
    W(ul_open())
    W(li("Barracuda: Linger Duration rescaled from 1.5/2/2.5/3s to 2s", b([1.5, 2, 2.5, 3], 2)))
    W(li("Barracuda: Now causes Slark's attacks to apply non-stacking debuff that reduces the target's armor by 1/2/3/4 for 2s", t("NEW"), extra=inline_note("Debuff is applied only when Slark is under the effect of Barracuda")))
    W(ul_close())
    W(ability("Depth Shroud", slug="slark_depth_shroud"))
    W(ul_open())
    W(li("Radius decreased from 250 to 225", b(250, 225)))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 20 Talent Shadow Dance Attack Speed increased from +90 to +100", b(90, 100)))
    W(li("Level 25 Talent Essence Shift Duration decreased from +40s to +35s", b(40, 35)))
    W(ul_close())

    # Snapfire
    W(hero_header("Snapfire"))
    W(ul_open())
    W(hero_stat_card())
    W(li("Base Damage increased by 14", bstat_h("Snapfire", "AttackDamageMin", "7.37e", 14), extra=note_box(hero="Snapfire", field="AttackDamageMin", before_patch="7.37e")))
    W(li("Strength gain increased from 3.2 to 3.5", b(3.2, 3.5)))
    W(li("Agility gain increased from 1.2 to 1.9", b(1.2, 1.9)))
    W(li("Intelligence gain increased from 2.1 to 2.2", b(2.1, 2.2)))
    W(li("Damage gain per level decreased from +4.6 to +3.4", b(4.6, 3.4)))
    W(li("Damage at level 30 decreased by 43 (from 212-218 to 169-175)", br(212, 218, 169, 175)))
    W(li("Damage at level 1 unchanged (51-57)", t("MISC")))
    W(ul_close())
    W(ability("Lil' Shredder", slug="snapfire_lil_shredder"))
    W(ul_open())
    W(li("Attack Damage increased from 30% to 35%", b(30, 35)))
    W(ul_close())

    # Sniper
    W(hero_header("Sniper"))
    W(ability("Take Aim", slug="sniper_take_aim"))
    W(ul_open())
    W(li("Now has an overhead indicator when the ability is active", t("QoL")))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 10 Talent +10% Shrapnel Movement Slow replaced with +55 Take Aim Bonus Attack Range", t("SWAP")))
    W(li("Level 15 Talent +1s Take Aim Duration replaced with +150 Assassinate Damage", t("SWAP")))
    W(li("Level 15 Talent +30 Attack Speed replaced with +45 Attack Speed During Take Aim", t("SWAP")))
    W(li("Level 20 Talent +15 Take Aim Armor replaced with +2s Take Aim Duration", t("SWAP")))
    W(ul_close())

    # Spectre
    W(hero_header("Spectre"))
    W(ul_open())
    W(hero_stat_card())
    W(li(attr_change("Agility", "Universal"), t("REWORK")))
    W(li("Base Damage decreased by 2", bstat_h("Spectre", "AttackDamageMin", "7.37e", -2), extra=note_box(hero="Spectre", field="AttackDamageMin", before_patch="7.37e")))
    W(li("Damage gain per level increased from +2.1 to +2.8", b(2.1, 2.8)))
    W(li("Damage at level 30 increased by 27 (from 122-126 to 149-153)", br(122, 126, 149, 153)))
    W(li("Damage at level 1 unchanged (48-52)", t("MISC")))
    W(ul_close())
    W(facet_change("spectre_forsaken",
        old_desc=["Desolate deals 60% of its damage if the target has only non-hero allies within range", "Spectral Dagger applies an instance of Desolate"],
        new_desc=["Desolate deals 1.75x damage, but Spectre's illusions can no longer trigger Desolate"],
        old_ability="spectre_desolate",
        new_ability="spectre_desolate"))
    W(facet_header("spectre_twist_the_knife"))
    W(ul_open())
    W(li("Reality: No longer decreases cooldown", t("DEL")))
    W(ul_close())
    W(ability("Dispersion", slug="spectre_dispersion"))
    W(ul_open())
    W(li("Damage Reflected decreased from 11/14/17/20 to 7/11/15/19%", b([11, 14, 17, 20], [7, 11, 15, 19])))
    W(ul_close())
    W(ability("Shadow Step", slug="spectre_shadow_step"))
    W(ul_open())
    W(li("Cooldown increased from 60/50/40s to 60/55/50s", b([60, 50, 40], [60, 55, 50], l=True)))
    W(ul_close())
    W(ability("Reality", slug="spectre_reality"))
    W(ul_open())
    W(li("Cooldown decreased from 3s to 1.5s", b(3, 1.5, l=True)))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 25 Talent +30% Haunt Illusion Damage replaced with +25% All Illusion Damage", t("SWAP")))
    W(ul_close())

    # Spirit Breaker
    W(hero_header("Spirit Breaker"))
    W(facet_header("spirit_breaker_imbalanced"))
    W(ul_open())
    W(li("Removed", t("DEL"), extra=inline_note("That's also the facet's name, not the description")))
    W(ul_close())
    W(new_facet("spirit_breaker_bulls_hit", desc=[
        "Greater Bash: Bash chance increases if you've bashed more than one hero within the last 10s. Each additional hero past the first increases Greater Bash chance by 17%" + " " + inline_note("Bash chance stacks expire independently"),
    ]))
    W(ability("Planar Pocket", slug="spirit_breaker_planar_pocket"))
    W(ul_open())
    W(li("Duration increased from 6s to 7s", b(6, 7)))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 20 Talent +17% Greater Bash Chance replaced with -0.3s Greater Bash Cooldown", t("SWAP")))
    W(li("Level 25 Talent Greater Bash Damage decreased from +25% to +20%", b(25, 20)))
    W(ul_close())

    # Storm Spirit
    W(hero_header("Storm Spirit"))
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 10 Talent +20 Overload Damage replaced with +20 Overload Attack/Movement Speed Slow", t("SWAP")))
    W(ul_close())

    # Sven
    W(hero_header("Sven"))
    W(ul_open())
    W(li("Base Armor increased by 1", bstat_h("Sven", "ArmorPhysical", "7.37e", 1), extra=note_box(hero="Sven", field="ArmorPhysical", before_patch="7.37e")))
    W(li("Base Strength decreased from 25 to 23", b(25, 23)))
    W(li("Base Agility decreased from 21 to 18", b(21, 18)))
    W(li("Strength gain increased from 3.2 to 3.5", b(3.2, 3.5)))
    W(ul_close())
    W(facet_header("sven_heavy_plate"))
    W(ul_open())
    W(li("Warcry: Physical Barrier Amount increased from 60/120/180/240 to 70/140/210/280", b([60, 120, 180, 240], [70, 140, 210, 280])))
    W(ul_close())
    W(ability("Wrath of God", slug="sven_wrath_of_god", innate=False))
    W(ul_open())
    W(li("No longer decreases Sven's base damage", t("BUFF")))
    W(li("Bonus Damage per STR decreased from 0.4/0.5/0.6/0.7 to 0/0.3/0.4/0.5", b([0.4, 0.5, 0.6, 0.7], [0, 0.3, 0.4, 0.5])))
    W(ul_close())
    W(ability("Storm Hammer", slug="sven_storm_bolt"))
    W(ul_open())
    W(li("Radius rescaled from 270 to 250/270/290/310", b(270, [250, 270, 290, 310])))
    W(ul_close())
    W(ability("Great Cleave", slug="sven_great_cleave"))
    W(ul_open())
    W(li("Cleave Distance decreased from 700 to 400/500/600/700", b(700, [400, 500, 600, 700])))
    W(li("Cleave End Width decreased from 360 to 270/300/330/360", b(360, [270, 300, 330, 360])))
    W(li("Cleave Damage rescaled from 40/60/80/100% to 50/65/80/95%", b([40, 60, 80, 100], [50, 65, 80, 95])))
    W(ul_close())
    W(ability("Warcry", slug="sven_warcry"))
    W(ul_open())
    W(li("Bonus Speed decreased from 10/14/18/22% to 6/9/12/15%", b([10, 14, 18, 22], [6, 9, 12, 15])))
    W(li("Bonus Armor rescaled from 6/8/10/12 to 5/8/11/14", b([6, 8, 10, 12], [5, 8, 11, 14])))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 10 Talent +20 Attack Speed replaced with +10% Vanquisher Bonus Damage", t("SWAP")))
    W(ul_close())

    # Techies
    W(hero_header("Techies"))
    W(ul_open())
    W(hero_stat_card())
    W(li("Base Damage increased by 17", bstat_h("Techies", "AttackDamageMin", "7.37e", 17), extra=note_box(hero="Techies", field="AttackDamageMin", before_patch="7.37e")))
    W(li("Damage at level 1 increased by 3 (from 43-45 to 46-48)", br(43, 45, 46, 48)))
    W(li("Strength gain increased from 2.5 to 2.6", b(2.5, 2.6)))
    W(li("Agility gain increased from 1.3 to 1.8", b(1.3, 1.8)))
    W(li("Intelligence gain decreased from 3.0 to 2.8", b(3, 2.8)))
    W(li("Damage gain per level decreased from +4.8 to +3.2", b(4.8, 3.2)))
    W(li("Damage at level 30 decreased by 52 (from 210-212 to 158-160)", br(210, 212, 158, 160)))
    W(ul_close())
    W(facet_change("techies_backpack",
        old_desc=["Techies can use items in their backpack as if they were in their inventory"],
        new_desc=["Techies stack all previously selected Enchantments onto newly crafted Neutral Items",
                  "Also allows to have two Tier 5 Enchantments by recrafting a tier 5 item" + " " + inline_note("Further re-crafts will replace only the second Tier 5 Enchantment. The first one can't be replaced. It is possible to have two similar Enchantments at the same time")]))
    W(ability("Minefield Sign", slug="techies_minefield_sign"))
    W(ul_open())
    W(li("Now also causes Sticky Bombs and Proximity Mines within the radius to deal 15% more damage", t("NEW")))
    W(li("Cast Point decreased from 1.5s to 1.25s", b(1.5, 1.25, l=True)))
    W(ul_close())

    # Templar Assassin
    W(hero_header("Templar Assassin"))
    W(ul_open())
    W(li("Agility gain increased from 3.2 to 3.4", b(3.2, 3.4)))
    W(ul_close())
    W(new_facet("templar_assassin_hidden_reach", desc=[
        "Meld: When in Meld, Templar Assassin gradually increases her attack range by up to an additional 400 range over the course of 1s",
    ]))
    W(ability("Psi Blades", slug="templar_assassin_psi_blades"))
    W(ul_open())
    W(li("Psi Blade Range decreased from 550/600/650/700 to 400/500/600/700", b([550, 600, 650, 700], [400, 500, 600, 700])))
    W(li("Split Amount decreased from 85/90/95/100% to 70/80/90/100%", b([85, 90, 95, 100], [70, 80, 90, 100])))
    W(ul_close())
    W(ability("Psionic Trap", slug="templar_assassin_psionic_trap"))
    W(ul_open())
    W(li("Aghanim's Scepter no longer grants +100 bonus damage", t("DEL")))
    W(ul_close())
    W(ability("Psionic Projection", slug="templar_assassin_trap_teleport"))
    W(ul_open())
    W(li("Bonus Damage upon arrival increased from 300 to 375", b(300, 375)))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 10 Talent +20 Refraction Damage replaced with +2.5s Meld Debuff Duration", t("SWAP")))
    W(li("Level 20 Talent +3 Meld Armor Reduction replaced with +40 Refraction Damage", t("SWAP")))
    W(ul_close())

    # Terrorblade
    W(hero_header("Terrorblade"))
    W(ability("Terror Wave", slug="terrorblade_terror_wave"))
    W(ul_open())
    W(li("Metamorphosis Duration increased from 10s to 15s", b(10, 15)))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 10 Talent +10% Conjure Image Damage replaced with -2s Conjure Image Cooldown", t("SWAP")))
    W(li("Level 10 Talent -4s Reflection Cooldown replaced with +1s Reflection Duration", t("SWAP")))
    W(ul_close())

    # Tidehunter
    W(hero_header("Tidehunter"))
    W(facet_header("tidehunter_sizescale"))
    W(ul_open())
    W(li("No longer reduces base Strength", t("BUFF")))
    W(ul_close())
    W(ability("Kraken Shell", slug="tidehunter_kraken_shell"))
    W(ul_open())
    W(li("Now has 50% block value against creeps", t("NERF")))
    W(li("Now can be activated to double the block amount at the cost of 40% movement speed. Lasts 4 seconds. Mana Cost: 45. Cooldown: 30s", t("NEW")))
    W(ul_close())

    # Timbersaw
    W(hero_header("Timbersaw"))
    W(facet_header("shredder_second_chakram"))
    W(ul_open())
    W(li("Mana Cost increased from 100 to 100/140/180", b(100, [100, 140, 180], l=True)))
    W(li("Damage decreased from 110/155/200 to 100/150/200", b([110, 155, 200], [100, 150, 200])))
    W(ul_close())
    W(ability("Chakram", slug="shredder_chakram"))
    W(ul_open())
    W(li("Mana Cost increased from 75/125/175 to 100/140/180", b([75, 125, 175], [100, 140, 180], l=True)))
    W(li("Pass Damage decreased from 110/155/200 to 100/150/200", b([110, 155, 200], [100, 150, 200])))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 20 Talent +20% Magic Resistance replaced with Exposure Therapy Heals for 7 HP Per Tree Destroyed", t("SWAP")))
    W(ul_close())

    # Tinker
    W(hero_header("Tinker"))
    W(ability("Laser", slug="tinker_laser"))
    W(ul_open())
    W(li("Aghanim's Scepter current/maximum health reduction increased from 10% to 15%", b(10, 15)))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 25 Talent Rearm Grants 50% Bonus Magic Resistance replaced with +10s Defense Matrix Duration", t("SWAP")))
    W(li("Level 15 Talent Laser Damage increased from +40 to +50", b(40, 50)))
    W(li("Level 25 Talent Laser AoE decreased from 250 to 200", b(250, 200)))
    W(ul_close())

    # Tiny
    W(hero_header("Tiny"))
    W(facet_header("tiny_crash_landing"))
    W(ul_open())
    W(li("Toss: Bonus Landing Damage decreased from 20/25/30/35% to 20%", b([20, 25, 30, 35], 20)))
    W(ul_close())
    W(ability("Insurmountable", slug="tiny_insurmountable", innate=False))
    W(ul_open())
    W(li("Slow Resistance also reduces the impact of Attack Speed slows", t("NEW")))
    W(ul_close())
    W(ability("Avalanche", slug="tiny_avalanche"))
    W(ul_open())
    W(li("Damage increased from 80/160/240/320 to 100/200/300/400", b([80, 160, 240, 320], [100, 200, 300, 400])))
    W(li("No longer deals bonus damage to tossed units", t("DEL")))
    W(ul_close())
    W(ability("Toss", slug="tiny_toss"))
    W(ul_open())
    W(li("Damage increased from 80/160/240/320 to 90/180/270/360", b([80, 160, 240, 320], [90, 180, 270, 360])))
    W(ul_close())

    # Treant Protector
    W(hero_header("Treant Protector"))
    W(ability("Nature's Guise", slug="treant_natures_guise"))
    W(ul_open())
    W(li("Aghanim's Shard will not turn Treant Protector invisible, if he is currently attacking an enemy", t("NERF")))
    W(ul_close())
    W(ability("Living Armor", slug="treant_living_armor"))
    W(ul_open())
    W(li("Mana Cost decreased from 55 to 40/45/50/55", b(55, [40, 45, 50, 55], l=True)))
    W(li("Heal per second increased from 2/3/4/5 to 3/4/5/6", b([2, 3, 4, 5], [3, 4, 5, 6])))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 10 Talent -4s Nature's Grasp Cooldown replaced with +2.5% Nature's Guise Movement Speed", t("SWAP")))
    W(ul_close())

    # Troll Warlord
    W(hero_header("Troll Warlord"))
    W(facet_change("troll_warlord_bad_influence",
        old_desc=["Battle Trance grants allied heroes 40% of the attack speed bonus"],
        new_desc=["During Battle Trance, Troll Warlord has increased max Fervor stacks and no attack speed limit. Battle Trance grants allied heroes 50% of the attack speed bonus. Battle Trance Max Fervor Stacks: 15"],
        old_ability="troll_warlord_battle_trance",
        new_ability="troll_warlord_battle_trance"))
    W(ability("Fervor", slug="troll_warlord_fervor"))
    W(ul_open())
    W(li("Aghanim's Shard no longer increases Max Stacks", t("DEL")))
    W(ul_close())
    W(ability("Battle Trance", slug="troll_warlord_battle_trance"))
    W(ul_open())
    W(li("Now follows global Lifesteal rules (as a result, gained 40% creep penalty)", t("NERF")))
    W(ul_close())

    # Tusk
    W(hero_header("Tusk"))
    W(facet_header("tusk_facet_fist_bump"))
    W(ul_open())
    W(li("Cooldown decreased from 24/21/18/15s to 23/20/17/14s", b([24, 21, 18, 15], [23, 20, 17, 14], l=True)))
    W(li("Movement Bonus rescaled from 10/15/20/25% to 11/14/17/20%", b([10, 15, 20, 25], [11, 14, 17, 20])))
    W(ul_close())
    W(ability("Walrus Kick", slug="tusk_walrus_kick"))
    W(ul_open())
    W(li("Kick Push Distance decreased from 1400 to 1200", b(1400, 1200)))
    W(li("Slow Duration decreased from 4s to 2s", b(4, 2)))
    W(li("Damage increased from 350 to 550", b(350, 550)))
    W(li("Can no longer be cast while Snowballed (Similar to Walrus Punch!)", t("DEL")))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 10 Talent +25 Tag Team/Drinking Buddies Damage replaced with +2s Tag Team/Drinking Buddies Buff Duration", t("SWAP")))
    W(ul_close())

    # Underlord
    W(hero_header("Underlord"))
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 10 Talent +60 Firestorm Radius replaced with +15s Atrophy Aura Duration", t("SWAP")))
    W(li("Level 20 Talent Firestorm Burn Damage decreased from +0.8% to +0.6%", b(0.8, 0.6)))
    W(li("Level 25 Talent Pit of Malice Root decreased from +0.5s to +0.4s", b(0.5, 0.4)))
    W(ul_close())

    # Undying
    W(hero_header("Undying"))
    W(ability("Decay", slug="undying_decay"))
    W(ul_open())
    W(li("Damage increased from 10/50/90/130 to 20/60/100/140", b([10, 50, 90, 130], [20, 60, 100, 140])))
    W(ul_close())
    W(ability("Soul Rip", slug="undying_soul_rip"))
    W(ul_open())
    W(li("Mana Cost rescaled from 100 to 80/90/100/110", b(100, [80, 90, 100, 110], l=True)))
    W(ul_close())
    W(ability("Flesh Golem", slug="undying_flesh_golem"))
    W(ul_open())
    W(li("Slow decreased from 35/40/45% to 30/35/40%", b([35, 40, 45], [30, 35, 40])))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 10 Talent Decay Damage decreased from +50 to +40", b(50, 40)))
    W(ul_close())

    # Ursa
    W(hero_header("Ursa"))
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 10 Talent Fury Swipes Reset Time decreased from +15s to +12s", b(15, 12)))
    W(li("Level 15 Talent Fury Swipes Damage decreased from +7 to +5", b(7, 5)))
    W(ul_close())

    # Vengeful Spirit
    W(hero_header("Vengeful Spirit"))
    W(ul_open())
    W(hero_stat_card())
    W(li(attr_change("Universal", "Agility"), t("REWORK")))
    W(li("Base Damage increased by 17", bstat_h("Vengeful Spirit", "AttackDamageMin", "7.37e", 17), extra=note_box(hero="Vengeful Spirit", field="AttackDamageMin", before_patch="7.37e")))
    W(li("Damage at level 1 decreased by 4 (from 51-57 to 47-53)", br(51, 57, 47, 53)))
    W(li("Strength gain increased from 2.1 to 2.6", b(2.1, 2.6)))
    W(li("Agility gain increased from 2.1 to 3.2", b(2.1, 3.2)))
    W(li("Intelligence gain increased from 1.2 to 1.5", b(1.2, 1.5)))
    W(li("Damage gain per level decreased from +3.8 to +3.2", b(3.8, 3.2)))
    W(li("Damage at level 30 decreased by 36 (from 189-195 to 153-159)", br(189, 195, 153, 159)))
    W(ul_close())
    W(ability("Retribution", slug="vengefulspirit_retribution"))
    W(ul_open())
    W(li("Bonus damage increased from 10% to 20%", b(10, 20)))
    W(ul_close())

    # Venomancer
    W(hero_header("Venomancer"))
    W(ul_open())
    W(hero_stat_card())
    W(li("Base Damage increased by 21", bstat_h("Venomancer", "AttackDamageMin", "7.37e", 21), extra=note_box(hero="Venomancer", field="AttackDamageMin", before_patch="7.37e")))
    W(li("Damage at level 1 increased by 5 (from 40-43 to 45-48)", br(40, 43, 45, 48)))
    W(li("Strength gain increased from 2.0 to 2.1", b(2, 2.1)))
    W(li("Agility gain increased from 2.0 to 2.8", b(2, 2.8)))
    W(li("Intelligence gain increased from 1.4 to 1.8", b(1.4, 1.8)))
    W(li("Damage gain per level decreased from +3.8 to +3", b(3.8, 3)))
    W(li("Damage at level 30 decreased by 27 (from 179-182 to 152-155)", br(179, 182, 152, 155)))
    W(ul_close())

    # Viper
    W(hero_header("Viper"))
    W(ability("Nosedive", slug="viper_nose_dive"))
    W(ul_open())
    W(li("Now also releases Nethertoxin upon landing", t("NEW"), extra=inline_note("Multiple Nethertoxins do not stack")))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 10 Talent +4% Poison Attack Magic Resistance Reduction replaced with +1s Viper Strike Duration", t("SWAP")))
    W(li("Level 25 Talent Become Universal replaced with Nethertoxin Radius increases by 25 every 0.5s", t("SWAP")))
    W(ul_close())

    # Visage
    W(hero_header("Visage"))
    W(ul_open())
    W(hero_stat_card())
    W(li("Base Damage increased by 17", bstat_h("Visage", "AttackDamageMin", "7.37e", 17), extra=note_box(hero="Visage", field="AttackDamageMin", before_patch="7.37e")))
    W(li("Damage at level 1 increased by 3 (from 42-52 to 45-55)", br(42, 52, 45, 55)))
    W(li("Strength gain increased from 2.4 to 2.8", b(2.4, 2.8)))
    W(li("Agility gain increased from 1.0 to 1.3", b(1, 1.3)))
    W(li("Intelligence gain increased from 2.4 to 2.9", b(2.4, 2.9)))
    W(li("Damage gain per level decreased from +4.1 to +3.2", b(4.1, 3.2)))
    W(li("Damage at level 30 decreased by 33 (from 189-199 to 156-166)", br(189, 199, 156, 166)))
    W(ul_close())
    W(facet_header("visage_sepulchre"))
    W(ul_open())
    W(li("Grave Chill: Radius increased from 250 to 300", b(250, 300)))
    W(li("Grave Chill: Secondary Target Penalty decreased from 75% to 50%", b(75, 50, l=True)))
    W(ul_close())
    W(facet_header("visage_faithful_followers"))
    W(ul_open())
    W(li("Summon Familiars: Familiar Gold Bounty decreased from 70 to 50", b(70, 50, l=True)))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 10 Talent -3s Grave Chill Cooldown replaced with +4 Lurker Max Stacks", t("SWAP")))
    W(ul_close())

    # Void Spirit
    W(hero_header("Void Spirit"))
    W(ul_open())
    W(hero_stat_card())
    W(li("Base Damage increased by 18", bstat_h("Void Spirit", "AttackDamageMin", "7.37e", 18), extra=note_box(hero="Void Spirit", field="AttackDamageMin", before_patch="7.37e")))
    W(li("Base Strength increased from 21 to 22", b(21, 22)))
    W(li("Damage at level 1 increased by 3 (from 48-52 to 51-55)", br(48, 52, 51, 55)))
    W(li("Strength gain increased from 2.3 to 2.6", b(2.3, 2.6)))
    W(li("Intelligence gain increased from 2.5 to 3.1", b(2.5, 3.1)))
    W(li("Damage gain per level decreased from +4.9 to +3.6", b(4.9, 3.6)))
    W(li("Damage at level 30 decreased by 47 (from 220-224 to 173-177)", br(220, 224, 173, 177)))
    W(ul_close())
    W(ability("Aether Remnant", slug="void_spirit_aether_remnant"))
    W(ul_open())
    W(li("Damage increased from 70/120/170/220 to 85/135/185/235", b([70, 120, 170, 220], [85, 135, 185, 235])))
    W(ul_close())

    # Warlock
    W(hero_header("Warlock"))
    W(ul_open())
    W(li("Base damage increased by 3", bstat_h("Warlock", "AttackDamageMin", "7.37e", 3), extra=note_box(hero="Warlock", field="AttackDamageMin", before_patch="7.37e") + inline_note("Damage at level 1 increased from 49-59 to 52-62")))
    W(ul_close())
    W(ability("Upheaval", slug="warlock_upheaval"))
    W(ul_open())
    W(li("Slow linger duration decreased from 3s to 1s", b(3, 1)))
    W(ul_close())

    # Weaver
    W(hero_header("Weaver"))
    W(ability("The Swarm", slug="weaver_the_swarm"))
    W(ul_open())
    W(li("Attacks To Destroy increased from 6/6/8/8 to 6/7/8/9 (for heroes increased from 3/3/4/4 to 3/4/4/5)", b([6, 6, 8, 8], [6, 7, 8, 9])))
    W(ul_close())

    # Windranger
    W(hero_header("Windranger"))
    W(ul_open())
    W(hero_stat_card())
    W(li("Damage at level 1 rescaled from 46-52 to 44-56", br(46, 52, 44, 56)))
    W(li("Base Damage increased by 14-20", bstat_h("Windranger", "AttackDamageMin", "7.37e", 14), extra=note_box(hero="Windranger", field="AttackDamageMin", before_patch="7.37e", extra_note="Damage spread increased from 6 to 12")))
    W(li("Base Intelligence decreased from 21 to 18", b(21, 18)))
    W(li("Strength gain increased from 2.0 to 2.6", b(2, 2.6)))
    W(li("Agility gain increased from 1.4 to 1.7", b(1.4, 1.7)))
    W(li("Intelligence gain increased from 2.4 to 3.2", b(2.4, 3.2)))
    W(li("Damage gain per level decreased from +4.1 to +3.4", b(4.1, 3.4)))
    W(li("Damage at level 30 decreased by 32-26 (from 193-199 to 161-173)", br(193, 199, 161, 173)))
    W(ul_close())
    W(facet_group("windrunner_focusfire", "windrunner_whirlwind"))
    W(ul_open())
    W(li("Removed", t("DEL"), extra=inline_note("Focus Fire remains as Windranger's default ultimate")))
    W(ul_close())
    W(new_facet("windrunner_tangled", desc=[
        "Shackleshot: Shackleshot applies to all units and trees behind the target, each granting Windranger bonus attack damage for 6 seconds. Each shackled hero provides 12/20/28/36 damage, while trees and other units provide 50% less. Primary Shackleshot target doesn't provide any damage",
    ]))
    W(new_facet("windrunner_killshot", desc=[
        "Powershot: The arrow instantly executes enemy heroes below a certain health threshold. Execute threshold linearly increases with the channeling time. Min Execute Threshold: 5%, Max Execute Threshold: 9/10/11/12%. Health for execution is calculated after the arrow hits",
    ]))
    W(ability("Powershot", slug="windrunner_powershot"))
    W(ul_open())
    W(li("Mana Cost rescaled from 100 to 90/100/110/120", b(100, [90, 100, 110, 120], l=True)))
    W(ul_close())
    W(ability("Gale Force", slug="windrunner_gale_force"))
    W(ul_open())
    W(li("Mana Cost increased from 100 to 125", b(100, 125, l=True)))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 10 Talent -2s Shackleshot Cooldown replaced with +25 Easy Breezy Min/Max Movespeed", t("SWAP")))
    W(li("Level 10 Talent +20% Powershot Slow replaced with +1s Powershot Slow Duration", t("SWAP")))
    W(ul_close())

    # Winter Wyvern
    W(hero_header("Winter Wyvern"))
    W(ul_open())
    W(hero_stat_card())
    W(li(attr_change("Universal", "Intelligence"), t("REWORK")))
    W(li("Base Damage increased by 15-17", bstat_h("Winter Wyvern", "AttackDamageMin", "7.37e", 15), extra=note_box(hero="Winter Wyvern", field="AttackDamageMin", before_patch="7.37e", extra_note="Damage spread increased from 5 to 7")))
    W(li("Base Strength increased from 20 to 22", b(20, 22)))
    W(li("Damage at level 1 decreased from 42-47 to 40-47", br(42, 47, 40, 47)))
    W(li("Strength gain increased from 2.2 to 2.5", b(2.2, 2.5)))
    W(li("Agility gain increased from 1.5 to 1.7", b(1.5, 1.7)))
    W(li("Intelligence gain increased from 2.8 to 3.6", b(2.8, 3.6)))
    W(li("Damage gain per level decreased from +4.6 to +3.6", b(4.6, 3.6)))
    W(li("Base Attack Speed increased from 90 to 100", b(90, 100)))
    W(li("Damage at level 30 decreased by 45-43 (from 203-208 to 158-165)", br(203, 208, 158, 165)))
    W(ul_close())
    W(facet_group("winter_wyvern_heal_mana", "winter_wyvern_atk_range"))
    W(ul_open())
    W(li("Removed", t("DEL")))
    W(ul_close())
    W(new_facet("winter_wyvern_winterproof", desc=[
        "Cold Embrace: Can be cast on buildings. Chosen building isn't healed, but still protected from physical damage. Affected units or buildings gain 60% bonus attack damage after the cocoon thaws. Buff Duration: 6s",
        "Cold Embrace: If the building is under effect of both Cold Embrace and Glyph of Fortification, the buff duration is paused. Lane creeps don't have this interaction",
    ]))
    W(new_facet("winter_wyvern_recursive", desc=[
        "Winter's Curse: Makes all affected enemies take 125% of physical, magical and pure damage from Winter Wyvern. Whenever the cursed enemy dies, Winter's Curse is recast on the lowest health enemy hero affected by the Curse. The recast has minimum, maximum, and bonus durations equal to 50% of the default spell" + " " + inline_note("Can't be recast on illusions. Amount of recasts is unlimited. Durations are not affected by the amount of recasts and are always equal to 50% of the default Winter's Curse"),
    ]))
    W(ability("Eldwurm Scholar", slug="winter_wyvern_eldwurm_scholar", innate=True))
    W(ul_open())
    W(li("Now applies to Shrines of Wisdom instead of removed Wisdom Runes", t("MISC"), extra=inline_note("Effect and mechanics are not changed")))
    W(ul_close())
    W(ability("Winter's Curse", slug="winter_wyvern_winters_curse"))
    W(ul_open())
    W(li("Affected units no longer take increased magical and pure damage bonus from Winter Wyvern by default", t("DEL")))
    W(ul_close())

    # Witch Doctor
    W(hero_header("Witch Doctor"))
    W(facet_header("witch_doctor_voodoo_festeration"))
    W(ul_open())
    W(li("Removed", t("DEL")))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 20 Talent +30% Maledict Burst Damage replaced with +1% Target Max Health Voodoo Restoration Heal", t("SWAP")))
    W(li("Level 25 Talent +2% Target Max Health Voodoo Restoration Heal replaced with +8s Maledict Duration", t("SWAP")))
    W(ul_close())

    # Wraith King
    W(hero_header("Wraith King"))
    W(facet_header("skeleton_king_facet_bone_guard"))
    W(ul_open())
    W(li("Hero kills now give 2 skeleton charges", t("BUFF")))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 10 Talent +25% Wraithfire Blast Impact Damage/DPS replaced with +25%/-25% Bone Guard Duration / Cooldown", t("SWAP"), facet="skeleton_king_facet_bone_guard"))
    W(li("Level 10 Talent +25% Wraithfire Blast Impact Damage/DPS replaced with +15% Spectral Blade Curse Damage", t("SWAP"), facet="skeleton_king_facet_cursed_blade"))
    W(li("Level 20 Talent +40% Cleave replaced with +60 Attack Speed", t("SWAP")))
    W(li("Level 20 Talent +60 Attack Speed replaced with +5 Bone Guard Skeletons Spawned", t("SWAP"), facet="skeleton_king_facet_bone_guard"))
    W(li("Level 20 Talent +60 Attack Speed replaced with -25% Spectral Blade Curse Cooldown", t("SWAP"), facet="skeleton_king_facet_cursed_blade"))
    W(ul_close())

    # Zeus
    W(hero_header("Zeus"))
    W(facet_header("zuus_livewire"))
    W(ul_open())
    W(li("Static Field: Min Damage increased from 2% to 2.5/3/3.5/4%", b(2, [2.5, 3, 3.5, 4]), extra=inline_note("This is the same damage as the default Static Field, meaning it no longer deals decreased damage to enemies outside the Min Damage Range")))
    W(li("Static Field: Max Damage increased from 4/5/6/7% to 5/6/7/8%", b([4, 5, 6, 7], [5, 6, 7, 8])))
    W(ul_close())
    W(facet_header("zuus_divine_rampage"))
    W(ul_open())
    W(li("Thundergod's Wrath: Amplification per kill increased from 15% to 25%", b(15, 25)))
    W(ul_close())
    W(ability("Arc Lightning", slug="zuus_arc_lightning"))
    W(ul_open())
    W(li("Mana Cost increased from 75/80/85/90 to 75/85/95/105", b([75, 80, 85, 90], [75, 85, 95, 105], l=True)))
    W(li("Jump Radius decreased from 500 to 450", b(500, 450)))
    W(ul_close())
    W(ability("Heavenly Jump", slug="zuus_heavenly_jump"))
    W(ul_open())
    W(li("Leap Distance rescaled from 500 to 300/400/500/600", b(500, [300, 400, 500, 600])))
    W(li("Slow Duration decreased from 1.6s to 1.4s", b(1.6, 1.4)))
    W(li("Vision Radius is now affected by changes to Area of Effect", t("NEW")))
    W(ul_close())

    write_footer()
    save_html('patches/7.38.html')
