from patch.api import *


def build():
    write_head("7.39", "22.05.2025")

    # Auto-generated v2 scaffold for 7.39
    # Source: data/7.39_datafeed.json

    # ===== GENERAL UPDATES =====
    W(section("General Updates"))

    W(plain_header("Map Objectives"))
    W(unit_header("Tormentor", "../icons/units/npc_dota_miniboss.png", general=False, track=True))
    W(ul_open())
    W(li("First Spawn Time increased from 15:00 to 20:00", t("REWORK")))   # a clock time: no % (audit 2026-10-05)
    W(ul_close())
    W(ability("Unyielding Shield", icon_url="../icons/abilities/miniboss_unyielding_shield.png"))
    W(ul_open())
    W(li_formula("Barrier regeneration gain per minute decreased",
                 "40 + 5 per minute", "40 + 3.5 per minute",
                 lambda M: 40 + 5.0 * M, lambda M: 40 + 3.5 * M,
                 levels=[0, 5, 10, 15, 20, 25, 30, 40, 50, 60],
                 level_prefix='M', rework_badge=False,
                 inline_note_text="At 20 minutes: barrier decreased from 2500 + 140 regen to 2400 + 110 regen. At 40 minutes: barrier decreased from 2900 + 240 regen to 2800 + 180 regen"))
    W(li("Base barrier decreased from 2100 to 2000", b(2100, 2000)))
    W(ul_close())
    W(unit_header("Roshan", "../icons/units/npc_dota_roshan.png", general=False, track=True))
    # hidden (roshan_devotion), no picture of its own: the game's placeholder until a build gives it one (owner
    # 2026-11-07, scripts/fetch/extract_vpk_boss_icons.py PLACEHOLDER)
    W(ability("Strength of the Immortal", icon_url="../icons/abilities/roshan_devotion.png"))
    W(ul_open())
    W(li_formula("Armor Bonus per minute increased",
                 "0.375 per minute", "0.4 per minute",
                 lambda M: 0.375 * M, lambda M: 0.4 * M,
                 levels=[0, 5, 10, 15, 20, 25, 30, 40, 50, 60],
                 level_prefix='M', rework_badge=False))
    W(li_formula("Attack Damage Bonus per minute increased",
                 "6 per minute", "7 per minute",
                 lambda M: 6 * M, lambda M: 7 * M,
                 levels=[0, 5, 10, 15, 20, 25, 30, 40, 50, 60],
                 level_prefix='M', rework_badge=False))
    W(ul_close())
    W(ability("Roar of Retribution", icon_url="../icons/abilities/roshan_revengeroar.png"))
    W(ul_open())
    W(li("Now cast even if Roshan is Silenced or Stunned", t("NEW")))
    W(li("Now gives Roshan a strong dispel on cast", t("NEW")))
    W(li("Incoming Damage Buff Duration increased from 8s to 12s", b(8, 12)))
    W(li("Health Trigger threshold increased from 80% to 85%", b(80, 85)))
    W(li("Now triggers a message visible to everyone (similar to when Roshan's Banner is planted)", t("QoL")))
    W(ul_close())
    W(ability("Slam", icon_url="../icons/abilities/roshan_slam.png"))
    W(ul_open())
    W(li("Hero Duration increased from 2s to 4s", b(2, 4)))
    W(li("Non-Hero Duration increased from 4s to 8s", b(4, 8)))
    W(ul_close())

    W(plain_header("Terrain Changes", terrain_link="7.39"))
    W(subgroup("Trees"))
    W(ul_open())
    W(li("Several trees between the two neutrals camps on the easternmost region of the Dire side have been removed", t("DEL")))
    W(li("Many trees have been moved and adjusted in the Radiant Safe Lane pull area", t("REWORK")))
    W(li("Several trees have been added and adjusted near the Dire mid tier 2 tower", t("REWORK")))
    W(ul_close())
    W(subgroup("Towers"))
    W(ul_open())
    W(li("The top Radiant Tier 2 and the cliff to the right have been shifted to the west slightly", t("REWORK")))
    W(li("The mid Radiant Tier 2 tower has been shifted away from the Triangle, and trees around it have been adjusted", t("REWORK")))
    W(ul_close())
    W(subgroup("Camps"))
    W(ul_open())
    W(li("The Radiant Safe Lane small pull camp has been moved to the north, and trees added above it", t("REWORK")))
    W(li("The northern cliff edge, ramps and Large / Ancient camps of the Radiant triangle have been moved slightly southwest", t("REWORK")))
    W(li("Flooded camps in main jungles near the bounty runes have had their pull timers reduced", t("REWORK")))
    W(ul_close())
    W(subgroup("Watchers"))
    W(ul_open())
    W(li("Watchers no longer display the green AoE ring/potential vision when hovering sentry and observer wards", t("DEL")))
    W(li("Watchers now only display their potential vision areas when holding Alt", t("QoL")))
    W(li("The Dire triangle watcher has been moved slightly to the north", t("REWORK")))
    W(li("Watchers now can't be activated before the start of the game", t("NERF")))
    W(ul_close())
    W(subgroup("Roshan Pit"))
    W(ul_open())
    W(li("The ramp directly south of the bottom Roshan Pit has been moved north slightly", t("REWORK")))
    W(li("The ramp leading from the Dire triangle area to the river and bottom Roshan Pit has been moved slightly north and simplified to remove two small unpathable ledges", t("REWORK")))
    W(li("The Top Roshan Pit has been adjusted to be closer to the center of the Radiant / Dire cliffsides", t("REWORK")))
    W(li("The Bottom Roshan Pit has been moved northwest slightly towards the middle of the map", t("REWORK")))
    W(li("The Bottom Roshan Pit has been slightly rotated to face more towards the middle of the map", t("REWORK")))
    W(li("A dead spot has been fixed in the Bottom Roshan Pit", t("MISC")))
    W(ul_close())
    W(subgroup("Other"))
    W(ul_open())
    W(li("The Radiant triangle ramp leading behind the top Radiant Tier 2 has been shifted north", t("REWORK")))
    W(li("The ramps on the east side of the Radiant Triangle have been shifted to the north and east, and trees around them subsequently adjusted", t("REWORK")))
    W(li("A ramp has been added leading from the Radiant Triangle to behind the middle Radiant Tier 2", t("NEW")))
    W(li("A juke path has been added to the trees east of the Radiant mid tier 2 tower", t("NEW")))
    W(li("The cliff to the southwest near the ramp to Radiant midlane and the river has been slightly reduced in size", t("REWORK")))
    W(li("A path has been added closest to the Dire Bottom Tier 1 tower from the lane to the lotus pool", t("NEW")))
    W(li("The Dire bounty rune has been moved slightly to the east", t("REWORK")))
    W(li("The bottom lane lotus pool has been moved to the north and to the west, and many of the tree paths have been adjusted", t("REWORK")))
    W(li("The top lane lotus pool has been moved slightly to the north, and some of the tree paths have been adjusted", t("REWORK")))
    W(ul_close())

    # every Valve row is a row of its own, each mechanic its own block, as 7.38 Lifesteal (owner 2026-10-26: the old
    # version folded "Provides …" into an intro); generate_patch_code_v2._mechanic_blocks drafts it so
    W(plain_header("Health Restoration", new="New mechanic"))
    W(ul_open())
    # as 7.38 (owner 2026-11-04), and with formulas in blocks of their own: what it is, how it stacks, an example
    W(mech_story(
        "Lifesteal Amplification and Spell Lifesteal Amplification have been removed and a new umbrella stat has been created "
        "in their place: Health Restoration. It provides a percentage increase to the health gained from Lifesteal, Spell "
        "Lifesteal, and Health Regeneration, and also decreases those values when negative.",
        tags=("new", "del"),
        table=mech_table(["Lowest", "Highest"], [["<b>-100%</b>", "<b>100%</b>"]], labels=False)))
    W(mech_story(
        "Positive and Negative sources of Health Restoration stack diminishingly with each other. \"Stacking diminishingly\" is "
        "the same behavior as evasion and magic resistance. In other words, multiple smaller sources are less effective than "
        "one single large source.",
        table=mech_table(["Sources", "Total"], [
            ["Positive", mech_formula("1 - (1 - n0) * (1 - n1) * ...")],
            ["Negative", "Stacked the same way"],
            ["All", "The positive and negative values are added together"]])))
    W(mech_story(
        f"For example, a {mech_example('Sange')} and a Tier 4 Neutral Item with the {mech_example('Crude Enchantment')}:",
        table=mech_table(["Sange", "Crude Enchantment", "Total Health Restoration"], [
            ["<b>16%</b>", "<b>20%</b>", mech_formula("1 - (1 - 0.16) * (1 - 0.2)") + " = <b>32.8%</b>"]], labels=False)))
    W(li("Lifesteal Amplification and Spell Lifesteal Amplification have been removed and a new umbrella stat has been created in their place: Health Restoration", t("NEW"), force_tag="new del", covered=True))
    W(li("Provides a percentage increase to the health gained from Lifesteal, Spell Lifesteal, and Health Regeneration", t("NEW"), covered=True, extra=inline_note("Also decreases those values when negative")))
    W(li("Positive and Negative sources of Health Restoration stack diminishingly with each other", t("NEW"), covered=True, extra=inline_note("\"Stacking diminishingly\" is the same behavior as evasion and magic resistance. Given N sources of positive Health Restoration, the final value will be calculated as: 1 - (1 - n0) * (1 - n1) * ...<br><br>For example, if you have a Sange (16%) and a Tier 4 Neutral Item with the Crude Enchantment (20%), your total Health Restoration would be 1 - (1 - .16) * (1 - .2) = 32.8%. In other words, multiple smaller sources are less effective than one single large source.<br><br>Negative sources of Health Restoration are stacked the same way, and then the positive and negative values are added together for your final Health Restoration.")))
    W(li("Health Restoration cannot go lower than -100% and cannot go higher than 100%", t("NEW"), covered=True))
    W(ul_close())

    W(plain_header("Heal Amplification", new="Reworked mechanic"))
    W(ul_open())
    W(mech_story(
        "Sources of Heal Amplification now stack additively with each other instead of diminishingly. This includes both "
        "Incoming Heal Amplification and Outgoing Heal Amplification. Heal Amplification cannot go lower than <b>-100%</b> and "
        "has no upper limit.",
        tags=("rework",)))
    W(li("Sources of Heal Amplification now stack additively with each other instead of diminishingly", t("REWORK"), covered=True, extra=inline_note("This includes both Incoming Heal Amplification and Outgoing Heal Amplification")))
    W(li("Heal Amplification cannot go lower than -100% and has no upper limit", t("REWORK"), covered=True))
    W(ul_close())

    W(plain_header("General Changes"))
    W(ul_open())
    W(li("Effects that root and disarm are now considered Bind Effects and will have the status effect \"Bound\" overhead", t("QoL"), extra=inline_note("Example: Crystal Maiden’s Frostbite")))
    W(ul_close())

    # ===== ITEM UPDATES =====
    W(section("Item Updates"))
    W(item_header("Blink Dagger"))
    W(ul_open())
    W(li("Blink no longer has an overshoot range", t("BUFF")))
    W(ul_close())
    W(item_header("Overwhelming Blink"))
    W(ul_open())
    W(li("Overwhelming Blink no longer has an overshoot range", t("BUFF")))
    W(ul_close())
    W(item_header("Swift Blink"))
    W(ul_open())
    W(li("Swift Blink no longer has an overshoot range", t("BUFF")))
    W(ul_close())
    W(item_header("Arcane Blink"))
    W(ul_open())
    W(li("Arcane Blink no longer has an overshoot range", t("BUFF")))
    W(ul_close())
    W(item_header("Kaya"))
    W(ul_open())
    W(li("Mana Regen Amplification bonus decreased from +50% to +40%", b(50, 40)))
    W(li("No longer provides +20% Spell Lifesteal Amplification", t("DEL")))
    W(ul_close())
    W(item_header("Yasha and Kaya"))
    W(ul_open())
    W(li("No longer provides +25% Spell Lifesteal Amplification", t("DEL")))
    W(ul_close())
    W(item_header("Meteor Hammer"))
    W(ul_open())
    W(li("Mana Regen Amplification bonus decreased from +50% to +40%", b(50, 40)))
    W(li("No longer provides Spell Lifesteal Amplification", t("DEL")))
    W(ul_close())
    W(item_header("Sange"))
    W(ul_open())
    W(li("+20% Lifesteal and Health Regen Amplifications replaced with +16% Health Restoration", b(20, 16)))
    W(ul_close())
    W(item_header("Abyssal Blade"))
    W(ul_open())
    W(li("+25% Lifesteal and Health Regen Amplifications replaced with +20% Health Restoration", b(25, 20)))
    W(ul_close())
    W(item_header("Sange and Yasha"))
    W(ul_open())
    W(li("Status Resistance bonus decreased from +20% to +15%", b(20, 15)))
    W(li("+25% Lifesteal and Health Regen Amplifications replaced with +20% Health Restoration", b(25, 20)))
    W(ul_close())
    W(item_header("Kaya and Sange"))
    W(ul_open())
    W(li("+25% Lifesteal, Spell Lifesteal and Health Regen Amplifications replaced with +20% Health Restoration", b(25, 20)))
    W(ul_close())
    W(item_header("Orb of Frost"))
    # abilities before -> after: the game's tooltips of each patch (patch/item_ability_text.py)
    W(item_abilities_change(
        old=["Passive: Frost. Your attacks slow the target's movement by -13% (-6% against melee targets) and reduces heals, health regeneration, lifesteal and Spell lifesteal by 13%. Lasts for 3 seconds."],
        new=["Passive: Frost. Your attacks slow the target's movement by -13% (-6% against melee targets), and reduces Health Restoration by 13%. Lasts for 3 seconds."]))
    W(ul_open())
    W(li("Frost instead of reducing Healing, Health Regen, Lifesteal, and Spell Lifesteal by 13%, now reduces Health Restoration by 13%", t("NERF"), extra=inline_note("Health Restoration does not reduce incoming healing (it does since 7.41): the healing cut is gone")))
    W(li("Cost increased from 250 to 300", b(250, 300, l=True)))
    W(li("Frost's slow and health restoration reduction no longer stack with Orb of Corrosion and Eye of Skadi", t("DEL")))
    W(ul_close())
    W(item_header("Orb of Corrosion"))
    W(auto_components_change("Orb of Corrosion", "7.39"))
    # abilities before -> after: the game's tooltips of each patch (patch/item_ability_text.py)
    W(item_abilities_change(
        old=["Passive: Corrosion. Your attacks reduce the target's armor by -2, slows their movement by -16% (-8% against melee targets), and reduces heals, health regeneration, lifesteal and Spell lifesteal by 16% for 3 seconds."],
        new=["Passive: Corrosion. Your attacks reduce the target's armor by -2, slows their movement by -16% (-8% against melee targets), and reduces Health Restoration by 16%. Lasts for 3 seconds."]))
    W(ul_open())
    W(li("Corrosion instead of reducing Healing, Health Regen, Lifesteal, and Spell Lifesteal by 16%, now reduces Health Restoration by 16%", t("NERF"), extra=inline_note("Health Restoration does not reduce incoming healing (it does since 7.41): the healing cut is gone")))
    W(li("Total Cost increased from 1000 to 1050", b(1000, 1050, l=True)))
    W(li("Corrosion's slow and health restoration reduction no longer stack with Orb of Frost and Eye of Skadi", t("DEL")))
    W(ul_close())
    W(item_header("Eye of Skadi", changed=True))
    W(auto_components_change("Eye of Skadi", "7.39"))
    W(properties_change(
        old=[("BUFF", "+22 All Attributes"), ("DEL", "+250 Health"), ("DEL", "+250 Mana")],
        new=[("",     "+35 All Attributes",  b(22, 35))]))
    # abilities before -> after: the game's tooltips of each patch (patch/item_ability_text.py)
    W(item_abilities_change(
        old=["Passive: Cold Attack. Attacks lower enemy movement by -25% if they are melee and -50% if they are ranged. Attacks also lower enemy attack speed by -20%. Additionally it reduces all healing, lifesteal and regen by 40% Lasts for 3 seconds."],
        new=["Passive: Cold Attack. Attacks lower enemy movement by -25% if they are melee and -50% if they are ranged. Attacks also lower enemy attack speed by -20%. Additionally it reduces Health Restoration by 40% and Incoming Heals by 40% Lasts for 3 seconds."]))
    W(ul_open())
    W(li("No longer requires a 1050 gold recipe. Total Cost increased from 5300 to 5900", b(5300, 5900, l=True)))
    W(li("Cold Attack instead of reducing Healing, Health Regen, Lifesteal, and Spell Lifesteal by 40%, now reduces Health Restoration and Heal Amplification by 40%", t("MISC")))
    W(li("Cold Attack's slow and health restoration reduction no longer stack with Orb of Frost and Orb of Corrosion", t("DEL")))
    W(ul_close())
    W(item_header("Shiva's Guard"))
    # abilities before -> after: the game's tooltips of each patch (patch/item_ability_text.py)
    W(item_abilities_change(
        old=["Active: Arctic Blast. Emits a freezing wave that causes enemies to take 15% more damage from spells for 16 seconds, deals 200 magical damage and slows their movement by -40% for 4 seconds. Deals 150% damage to illusions. Radius: 900. Mana Cost: 75. Cooldown: 27s",
             "Passive: Freezing Aura. Reduces the attack speed of all enemies by -45 and all heals, regeneration and lifesteal by 25%. Radius: 1200."],
        new=["Active: Arctic Blast. Emits a freezing wave that causes enemies to take 15% more damage from spells for 16 seconds, deals 200 magical damage and slows their movement by -40% for 4 seconds. Deals 150% damage to illusions. Radius: 900. Mana Cost: 75. Cooldown: 27s",
             "Passive: Freezing Aura. Reduces the attack speed of all enemies by -45 and Health Restoration and Incoming Heal Amplification by 25%. Radius: 1200."]))
    W(ul_open())
    W(li("Freezing Aura instead of reducing Healing, Health Regen, Lifesteal, and Spell Lifesteal by 25%, now reduces Health Restoration and Heal Amplification by 25%", t("MISC")))
    W(ul_close())
    W(item_header("Bloodstone"))
    W(ul_open())
    W(li("Bloodpact cooldown decreased from 35s to 30s", b(35, 30, l=True)))
    W(ul_close())
    W(item_header("Eternal Shroud"))
    W(ul_open())
    W(li("Shroud Mana restoration increased from 20% to 25%", b(20, 25)))
    W(ul_close())
    W(item_header("Helm of the Dominator", changed=True))
    W(auto_components_change("Helm of the Dominator", "7.39"))
    W(ul_open())
    W(li("Recipe cost increased from 650 to 1125. Total Cost decreased from 2625 to 2550", b([650, 2625], [1125, 2550], l=True, slash=True, force_overall="buff")))
    W(li("Stats unchanged", t("MISC")))
    W(ul_close())
    W(item_header("Helm of the Overlord"))
    W(ul_open())
    W(li("Total Cost decreased from 5725 to 5650", b(5725, 5650, l=True)))
    W(ul_close())
    W(item_header("Glimmer Cape"))
    W(ul_open())
    W(li("Magic Resistance bonus decreased from +25% to +20%", b(25, 20)))
    W(li("Glimmer Barrier increased from 300 to 375", b(300, 375)))
    W(ul_close())
    W(item_header("Holy Locket"))
    W(ul_open())
    W(li("Holy Blessing Heal Amplification decreased from 25% to 15%", b(25, 15)))
    W(ul_close())
    W(item_header("Linken's Sphere"))
    W(ul_open())
    W(li("Health Regen bonus increased from +6 to +6.5", b(6, 6.5)))
    W(ul_close())
    W(item_header("Phylactery"))
    W(ul_open())
    W(li("Empower Spell Cooldown decreased from 12s to 10s", b(12, 10, l=True)))
    W(ul_close())
    W(item_header("Khanda"))
    W(ul_open())
    W(li("Recipe cost decreased from 1500 to 1300. Total Cost decreased from 5900 to 5700", b([1500, 5900], [1300, 5700], l=True, slash=True)))
    W(ul_close())
    W(item_header("Rod of Atos"))
    W(ul_open())
    W(li("Intelligence bonus decreased from +15 to +12", b(15, 12)))
    W(li("Cripple Mana Cost increased from 50 to 100", b(50, 100, l=True)))
    W(ul_close())
    W(item_header("Gleipnir"))
    W(ul_open())
    W(li("Intelligence bonus decreased from +15 to +12", b(15, 12)))
    W(li("Eternal Chains Mana Cost increased from 100 to 150", b(100, 150, l=True)))
    W(ul_close())
    W(item_header("Talisman of Evasion"))
    W(ul_open())
    W(li("Evasion bonus decreased from +20% to +15%", b(20, 15)))
    W(ul_close())
    W(item_header("Radiance"))
    W(ul_open())
    W(li("Evasion bonus decreased from +20% to +15%", b(20, 15)))
    W(ul_close())
    W(item_header("Urn of Shadows", changed=True))
    W(auto_components_change("Urn of Shadows", "7.39"))
    W(properties_change(old=[("DEL", "+125 Health")], new=[("NEW", "+2 All Attributes")]))
    W(ul_open())
    W(li("Recipe cost increased from 280 to 320. Total Cost decreased from 880 to 825", b([280, 880], [320, 825], l=True, slash=True, force_overall="buff")))
    W(ul_close())
    W(item_header("Spirit Vessel", changed=True))
    W(auto_components_change("Spirit Vessel", "7.39"))
    W(properties_change(old=[("DEL", "+375 Health")], new=[("NEW", "+10 All Attributes")]))
    # abilities before -> after: the game's tooltips of each patch (patch/item_ability_text.py)
    W(item_abilities_change(
        old=["Active: Soul Release. When used against enemies, it reduces health by 4% of current health per second, and reduces HP regeneration, healing, lifesteal and Spell lifesteal by 70%. Deals 25 damage per second. When used on allies, it provides 40 health regeneration per second. Lasts 8 seconds. If the unit is attacked by an enemy hero or Roshan, the effect is lost. Gains charges every time an enemy hero dies within 1400 units or the user dies. Only the closest Spirit Vessel to the dying hero will gain a charge. Cast Range: 750. Cooldown: 10s"],
        new=["Active: Soul Release. When used against enemies, it reduces health by 4% of current health per second, and reduces Health Restoration by 70% and incoming heals by 70%. Deals 25 damage per second. When used on allies, it provides 40 health regeneration per second. Lasts 8 seconds. If the unit is attacked by an enemy hero or Roshan, the effect is lost. Gains charges every time an enemy hero dies within 1400 units or the user dies. Only the closest Spirit Vessel to the dying hero will gain a charge. Cast Range: 750. Cooldown: 10s"]))
    W(ul_open())
    W(li("Soul Release when cast on enemy, instead of reducing Healing, Health Regen, Lifesteal, and Spell Lifesteal by 70%, now reduces Health Restoration and Heal Amplification by 70%", t("MISC")))
    W(li("Recipe cost unchanged. Total Cost decreased from 2780 to 2725 due to Urn of Shadows change", b(2780, 2725, l=True)))
    W(ul_close())
    W(item_header("Vladmir's Offering"))

    # ===== NEUTRAL ITEM UPDATES =====
    W(ul_open())
    W(li("Armor bonus decreased from +2 to +1", b(2, 1)))
    W(ul_close())
    W(section("Neutral Item Updates"))

    W(plain_header("Artifact changes", dynamics=False, sublabel=True))
    W(item_header("Orb of Destruction", removed="Neutral Item cycled out"))
    W(ul_open())
    W(li("Item Cycled Out", t("DEL")))
    W(ul_close())
    W(item_header("Pig Pole", removed="Neutral Item cycled out"))
    W(ul_open())
    W(li("Item Cycled Out", t("DEL")))
    W(ul_close())
    W(item_header("Trusty Shovel", removed="Neutral Item cycled out"))
    W(ul_open())
    W(li("Item Cycled Out", t("DEL")))
    W(ul_close())
    W(item_header("Chipped Vest", new="Returning Tier 1 Artifact"))
    W(ul_open())
    W(li("Passive: Chipper. Everytime you are attacked, you return 30 damage to heroes and 20 damage to creeps", t("NEW")))
    W(ul_close())
    W(item_header("Dormant Curio", new="New Tier 1 Artifact"))
    W(ul_open())
    W(li("Passive: Hidden Potential. Neutral Artifact you choose while holding Dormant Curio will have 30% increased potency", t("NEW"), extra=inline_note("Provides an Unleashed enchantment which improves some stats of the next non-curio artifact that you'll choose while crafting. Improved stats will have a special icon in the description to indicate that it is improved by Dormant Curio. All improvements will be listed in this summary under each item's section — This enchantment is tied to the next non-curio artifact you select. It will be saved as long as you keep the upgraded artifact. Selecting a new one will make you lose the Unleashed enchantment<br>This enchantment can't be retained with Techies' Spoon's Stash facet")))
    W(ul_close())
    W(item_header("Kobold Cup", new="New Tier 1 Artifact"))
    W(ul_open())
    W(li("Active: One for the Road. Increases movement speed of all allies within 1000 units by 10% for 6s. Mana Cost: 40. Cooldown: 40s", t("NEW")))
    W(ul_close())
    W(item_header("Sister's Shroud", new="New Tier 1 Artifact"))
    W(ul_open())
    W(li("Passive: Veiled. Whenever your health falls below 50% you gain a +200% evasion bonus for 8s. Each attack negated by evasion reduces this evasion bonus to 0.25x of its current value", t("NEW"), extra=inline_note("As a result the effect will provide +200/50/12.5/3.125/0.78% evasion after 0/1/2/3/4 evaded attacks. Triggers only from damage by player-controlled sources and Roshan")))
    W(li("Passive: Last Caress. Veiled cooldown is only reset if the wearer dies or kills an enemy hero", t("NEW")))
    W(ul_close())
    W(item_header("Gossamer Cape", removed="Neutral Item cycled out"))
    W(ul_open())
    W(li("Item Cycled Out", t("DEL")))
    W(ul_close())
    W(item_header("Iron Talon", removed="Neutral Item cycled out"))
    W(ul_open())
    W(li("Item Cycled Out", t("DEL")))
    W(ul_close())
    W(item_header("Brigand's Blade"))
    W(ul_open())
    W(li("Dormant Curio increases Dark Mercy's damage per increment from 3 to 3.9", t("NEW")))
    W(ul_close())
    W(item_header("Essence Ring"))
    W(ul_open())
    W(li("Dormant Curio increases Life Essence's health gained from 240 to 312", t("NEW")))
    W(ul_close())
    W(item_header("Mana Draught"))
    W(ul_open())
    W(li("Dormant Curio increases max mana restored from 4% to 5.2%", t("NEW")))
    W(li("Moved from Tier 1 to Tier 2", t("REWORK")))
    W(li("Bottoms Up base mana restored increased from 30 to 60", b(30, 60)))
    W(ul_close())
    W(item_header("Poor Man's Shield", new="Returning Tier 2 Artifact"))
    W(ul_open())
    W(li("Passive: Damage Block. Grants a 50% chance to block 30 damage from attacks on melee wielders, or 20 damage on ranged. Chance to proc increased to 100% against hero attacks", t("NEW")))
    W(li("Dormant Curio increases damage blocked from 30/20 to 39/26", t("NEW")))
    W(ul_close())
    W(item_header("Searing Signet"))
    W(ul_open())
    W(li("Dormant Curio increases Burn Through's total damage from 72 to 93.6", t("NEW")))
    W(ul_close())
    W(item_header("Tumbler's Toy"))
    W(ul_open())
    W(li("Dormant Curio increases Vault's jump distance from 300 to 390", t("NEW")))
    W(ul_close())
    W(item_header("Nemesis Curse", removed="Neutral Item cycled out"))
    W(ul_open())
    W(li("Item Cycled Out", t("DEL")))
    W(ul_close())
    W(item_header("Ninja Gear", removed="Neutral Item cycled out"))
    W(ul_open())
    W(li("Item Cycled Out", t("DEL")))
    W(ul_close())
    W(item_header("Gale Guard"))
    W(ul_open())
    W(li("Dormant Curio increases Cyclonic Shield's barrier amount from 250 to 325", t("NEW")))
    W(ul_close())
    W(item_header("Gunpowder Gauntlet"))
    W(ul_open())
    W(li("Dormant Curio increases Beat the Crowd's bonus magical damage from 120 to 156", t("NEW")))
    W(ul_close())
    W(item_header("Jidi Pollen Bag", new="New Tier 3 Artifact"))
    W(ul_open())
    W(li("Active: Pollinate. Spread pollen on enemies within 700 units, decreasing their Health Restoration by 20% for 12s and dealing 12% of the target's max health as damage over the duration. Damage interval: 1s. No Mana Cost. Cooldown: 45s", t("NEW"), extra=inline_note("Damage is non-lethal and classified as HP Loss (does not break Blink Dagger)")))
    W(li("Dormant Curio increases total max health damage from 12% to 15.6%", t("NEW")))
    W(ul_close())
    W(item_header("Psychic Headband", new="Returning Tier 3 Artifact"))
    W(ul_open())
    W(li("Active: Psychic Push. Pushes the target enemy away from you 400 distance. Cast Range: 600. No Mana Cost. Cooldown: 20s", t("NEW")))
    W(li("Dormant Curio increases push distance from 400 to 520", t("NEW")))
    W(ul_close())
    W(item_header("Serrated Shiv"))
    W(ul_open())
    W(li("Dormant Curio increases Gut 'Em's current health as damage from 8% to 10.4%", t("NEW")))
    W(li("Dormant Curio increases Gut 'Em's Roshan damage from 200 to 260", t("NEW")))
    W(ul_close())
    W(item_header("Whisper of the Dread"))
    W(ul_open())
    W(li("Dormant Curio increases Tunnel Vision's bonus spell damage from 10% to 13%", t("NEW")))
    W(ul_close())
    W(item_header("Ceremonial Robe", removed="Neutral Item cycled out"))
    W(ul_open())
    W(li("Item Cycled Out", t("DEL")))
    W(ul_close())
    W(item_header("Mind Breaker", removed="Neutral Item cycled out"))
    W(ul_open())
    W(li("Item Cycled Out", t("DEL")))
    W(ul_close())
    W(item_header("Ogre Seal Totem", removed="Neutral Item cycled out"))
    W(ul_open())
    W(li("Item Cycled Out", t("DEL")))
    W(ul_close())
    W(item_header("Crippling Crossbow"))
    # abilities before -> after: the game's tooltips of each patch (patch/item_ability_text.py)
    W(item_abilities_change(
        old=["Active: Hobble. Hits an enemy for 75 damage, then slows them by 80% and reduces healing effects by 40% for 4 seconds. The slow gradually fades over the duration of the spell. Cast Range: 800. Mana Cost: 50. Cooldown: 12s"],
        new=["Active: Hobble. Hits an enemy for 75 damage, then slows them by 80% and reduces Health Restoration by 40% for 4 seconds. The slow gradually fades over the duration of the spell. Cast Range: 800. Mana Cost: 50. Cooldown: 12s"]))
    W(ul_open())
    W(li("Dormant Curio increases Health Restoration reduction from 40% to 52%", t("NEW")))
    W(li("Hobble 40% Healing, Health Regen, Lifesteal and Spell Lifesteal reductions replaced with a new 40% Health Restoration reduction stat", t("NERF"), extra=inline_note("Health Restoration does not reduce incoming healing (it does since 7.41): the healing cut is gone")))
    W(ul_close())
    W(item_header("Dezun Bloodrite", new="New Tier 4 Artifact"))
    W(ul_open())
    W(li("Passive: Blood Invocation. Increases Spell AoE by 15%, but Spells now also cost health equal to 35% of their mana cost", t("NEW")))
    W(li("Dormant Curio increases AoE bonus from 15% to 19.5%", t("NEW")))
    W(ul_close())
    W(item_header("Giant's Maul", new="New Tier 4 Artifact"))
    W(ul_open())
    W(li("Passive: Crushing Blow. Your next attack is a critical strike that deals 150% of your attack's regular damage. Hitting an enemy with an empowered strike weakens them, decreasing their Movement Speed by 10%, Attack Speed by 15%, and Cast Speed by 20% for 4s. No Mana Cost. Cooldown: 15s", t("NEW")))
    W(li("Dormant Curio increases critical damage from 150% to 195%", t("NEW")))
    W(ul_close())
    W(item_header("Magnifying Monocle"))
    W(ul_open())
    W(li("Dormant Curio increases Keen Eye's bonus cast range from 125 to 162.5 and bonus attack range from 100 to 130", t("NEW")))
    W(ul_close())
    W(item_header("Outworld Staff", new="New Tier 4 Artifact"))
    W(ul_open())
    W(li("Active: Self-Exile: Removes the caster from the world, making them invulnerable and disabled for 0.7s. Caster loses 5% of their max health on return. This damage is not lethal, but it mutes Blink Dagger and similar items after the effect. Mana Cost: 40. Cooldown: 30s", t("NEW"), extra=inline_note("Tranquil Boots are not muted on this self-damage")))
    W(li("Dormant Curio increases duration from 0.7s to 0.91s", t("NEW")))
    W(ul_close())
    W(item_header("Pyrrhic Cloak"))
    W(ul_open())
    W(li("Dormant Curio increases Retribution's reflected damage from 75% to 97.5%", t("NEW")))
    W(ul_close())
    W(item_header("Magic Lamp", removed="Neutral Item cycled out"))
    W(ul_open())
    W(li("Item Cycled Out", t("DEL")))
    W(ul_close())
    W(item_header("Pirate Hat", removed="Neutral Item cycled out"))
    W(ul_open())
    W(li("Item Cycled Out", t("DEL")))
    W(ul_close())
    W(item_header("Book of the Dead"))
    W(ul_open())
    W(li("Dormant Curio increases Greater Demonic Summoning's duration from 65s to 84.5s", t("NEW")))
    W(li("Demonic Warrior damage type changed from Default to Runty", t("REWORK"), extra=inline_note("Runty units deal 25% less attack damage against heroes")))
    W(li("Demonic Archer damage type changed from Default to Piercing", t("REWORK"), extra=inline_note("Piercing units deal 50% more attack damage against non-hero units, but also deal 50% less damage to heroes and heavy units (buildings and siege creeps)")))
    W(li("Greater Demonic Summoning duration decreased from 75s to 65s", b(75, 65)))
    W(li("Demonic Warrior health decreased from 1800 to 1600", b(1800, 1600)))
    W(li("Demonic Archer health decreased from 1800 to 1300", b(1800, 1300)))
    W(ul_close())
    W(item_header("Divine Regalia", new="New Tier 5 Artifact"))
    W(ul_open())
    W(li("Passive: Exalted. Increases outgoing damage by 20%. If the wearer is killed, the item permanently loses the current Enchantment and turns into a Disgraced Regalia", t("NEW"), extra=inline_note("Enchantments retained with Techies' Spoon's Stash facet are unaffected with the exception of the last obtained Tier 5 enchantment. Unleashed enchantment from Dormant Curio artifact is lost as well")))
    W(li("Dormant Curio increases damage multiplier from 20% to 26%", t("NEW")))
    W(ul_close())
    W(item_header("Disgraced Regalia", new="New Tier 5 Artifact"))
    W(ul_open())
    W(li("Passive: Fallen. Has nothing to provide to one who dared to die", t("NEW")))
    W(li("Appears only to heroes that died with Divine Regalia artifact", t("NEW")))
    W(li("Since the 4th slot is taken by your current Artifact when recrafting items, it is possible to recraft Disgraced Regalia with working Tier 5 Enchantment", t("NEW"), extra=inline_note("The usual Divine Regalia still can reappear among the other 3 choices")))
    W(ul_close())
    W(item_header("Fallen Sky"))
    W(ul_open())
    W(li("Dormant Curio increases Fallen Sky's damage over time from 60 to 78, building impact damage from 75 to 97.5 and non-building impact damage from 150 to 195", t("NEW")))
    W(ul_close())
    W(item_header("Helm of the Undying", new="Returning Tier 5 Artifact"))
    W(ul_open())
    W(li("Passive: Death Delay. Survive for an extra 5 seconds after receiving a killing blow. Enemy heroes dying within 1200 units extends this effect by 5 seconds. Cooldown: 50s", t("NEW"), extra=inline_note("Procs before Wraith King's innate Vampiric Spirit ability, but after his Reincarnation ability or Aegis of the Immortal")))
    W(li("Dormant Curio increases base duration from 5s to 6.5s", t("NEW")))
    W(ul_close())
    W(item_header("Minotaur Horn"))
    W(ul_open())
    W(li("Dormant Curio increases Lesser Avatar's duration from 2s to 2.6s", t("NEW")))
    W(ul_close())
    W(item_header("Spider Legs"))
    W(ul_open())
    W(li("Dormant Curio increases Skitter's bonus movement speed from 20% to 26%", t("NEW")))
    W(ul_close())
    W(item_header("Stygian Desolator"))
    W(ul_open())
    W(li("Dormant Curio increases Greater Corruption's armor reduction from 13 to 16.9", t("NEW")))
    W(ul_close())
    W(item_header("Unrelenting Eye"))
    W(ul_open())
    W(li("Dormant Curio increases Relentless' base slow resistance from 100% to 130%", t("NEW")))
    W(ul_close())

    W(plain_header("Enchantment Changes", dynamics=False, sublabel=True))
    W(enchant_header("Alert"))
    W(ul_open())
    W(li("Now additionally provides +100 Attack Range (Melee & Ranged) at Tier 4", t("NEW")))
    W(li("Attack Speed bonus decreased from +10/17/24/35 to +10/17/24/31", b([10, 17, 24, 35], [10, 17, 24, 31])))
    W(ul_close())
    W(enchant_header("Brawny"))
    W(ul_open())
    W(li("Now additionally provides +25% Slow Resistance at Tier 4", t("NEW")))
    W(li("Health bonus decreased from +125/165/205/245 to +110/150/190/230", b([125, 165, 205, 245], [110, 150, 190, 230])))
    W(ul_close())
    W(enchant_header("Mystical"))
    W(ul_open())
    W(li("Now additionally provides +100 Cast Range at Tier 4", t("NEW")))
    W(li("Magic Resistance bonus decreased from +0/10/14/18% to +0/10/13/16%", b([0, 10, 14, 18], [0, 10, 13, 16])))
    W(ul_close())
    W(enchant_header("Quickened"))
    W(ul_open())
    W(li("Now additionally provides +15% Evasion at Tier 4", t("NEW")))
    W(ul_close())
    W(enchant_header("Tough"))
    W(ul_open())
    W(li("Now additionally provides +40% Knockback Resistance at Tier 4", t("NEW"), extra=inline_note("Decreases the distance pushed by forced movement effects from enemies by 40%")))
    W(li("Damage bonus decreased from +7/10/13/17 to +7/10/13/16", b([7, 10, 13, 17], [7, 10, 13, 16])))
    W(li("Armor bonus decreased from +0/4/7/10 to +0/4/6/8", b([0, 4, 7, 10], [0, 4, 6, 8])))
    W(ul_close())
    W(enchant_header("Vampiric"))
    W(ul_open())
    W(li("Now additionally provides +200 Bonus Night Vision at Tier 4", t("NEW")))
    W(ul_close())
    W(enchant_header("Crude"))
    W(ul_open())
    W(li("Now provides +20/30% Health Restoration", t("NEW")))
    W(li("No longer provides +20/30% Slow Resistance", t("DEL")))
    W(ul_close())
    W(enchant_header("Wise"))
    W(ul_open())
    W(li("Now also provides +15% Max Mana", t("NEW")))
    W(ul_close())

    # ===== HERO UPDATES =====
    W(section("Hero Updates"))

    # Abaddon
    W(hero_header("Abaddon"))
    W(facet_header("abaddon_mephitic_shroud"))
    W(ul_open())
    W(li("Removed", t("DEL")))
    W(ul_close())
    W(new_facet("abaddon_mists_of_fate",
        desc=f"Mist Coil also deals 40/60/80/100% attack damage and applies effects from items and abilities. Self damage when cast on an enemy is increased from 40% to 70%. {inline_note("Self damage is not affected by attack damage. This is exactly how it was with the previous Aghanim's Shard effect")}"))
    W(ability("Withering Mist", slug="abaddon_withering_mist"))
    W(ul_open())
    W(li("Instead of reducing Healing, Health Regen, Lifesteal, and Spell Lifesteal by 35%, now reduces Health Restoration by 35%", t("NERF"), extra=inline_note("Health Restoration does not reduce incoming healing (it does since 7.41): the healing cut is gone")))
    W(ul_close())
    W(ability("Mist Coil", slug="abaddon_death_coil"))
    W(ul_open())
    W(li("No longer upgraded with Aghanim's Shard", t("DEL")))
    W(ul_close())
    W(ability("Aphotic Shield", slug="abaddon_aphotic_shield"))
    W(ul_open())
    W(li("Aghanim's Shard: Deals 75% of absorbed damage to nearby enemies", t("NEW")))
    W(ul_close())

    # Alchemist
    W(hero_header("Alchemist"))
    W(facet_header("alchemist_dividends"))
    W(ul_open())
    W(li("Greevil's Greed: GPM per Aghanim's Scepter decreased from +75 to +70", b(75, 70)))
    W(ul_close())
    W(ability("Corrosive Weaponry", slug="alchemist_corrosive_weaponry"))
    W(ul_open())
    W(li("Max Stacks decreased from 10/12/14/16 to 7/10/13/16", b([10, 12, 14, 16], [7, 10, 13, 16])))
    W(li("Movement Slow per stack increased from 1.5/2/2.5/3% to 2/2.5/3/3.5%", b([1.5, 2, 2.5, 3], [2, 2.5, 3, 3.5])))
    W(li("Base Attack Damage Reduction per stack increased from 1.5/2/2.5/3% to 2/2.5/3/3.5%", b([1.5, 2, 2.5, 3], [2, 2.5, 3, 3.5])))
    W(ul_close())

    # Ancient Apparition
    W(hero_header("Ancient Apparition"))
    W(ability("Ice Vortex", slug="ancient_apparition_ice_vortex"))
    W(ul_open())
    W(li("Cast Range decreased from 1500 to 1200", b(1500, 1200)))
    W(li("Radius decreased from 300 to 275", b(300, 275)))
    W(ul_close())
    W(ability("Ice Blast", slug="ancient_apparition_ice_blast"))
    W(ul_open())
    W(li("Aghanim's Shard Cold Feet stun duration decreased from 60% to 50%", b(60, 50)))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 20 Talent Ice Blast Frostbitten Duration decreased from +5s to +4s", b(5, 4)))
    W(ul_close())

    # Anti-Mage
    W(hero_header("Anti-Mage"))
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 15 Talent Persecutor Min/Max Movement Slow increased from +5%/15% to +7.5%/15%", br(5, 15, 7.5, 15)))
    W(li("Level 20 Talent Mana Void Stun increased from +0.7s to +0.8s", b(0.7, 0.8)))
    W(ul_close())

    # Arc Warden
    W(hero_header("Arc Warden"))
    W(facet_header("arc_warden_runed_replica"))
    W(ul_open())
    W(li("Tempest Double: Level 1 now grants Arcane Rune instead of Invisibility Rune", t("REWORK"), extra=inline_note("All other levels are unchanged")))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 20 Talent Magnetic Field Cooldown Reduction decreased from 7s to 5s", b(7, 5)))
    W(li("Level 20 Talent Spark Wraith Damage increased from +40% to +50%", b(40, 50)))
    W(li("Level 25 Talent Spark Wraith Activation Delay Reduction increased from 1s to 1.1s", b(1, 1.1)))
    W(ul_close())

    # Axe
    W(hero_header("Axe"))
    W(facet_header("axe_call_out"))
    W(ul_open())
    W(li("Berserker's Call: Bonus Armor increased from +5 to +6", b(5, 6), extra=inline_note("Total value increased from 17/18/19/20 to 18/19/20/21 — " + b([17, 18, 19, 20], [18, 19, 20, 21]))))
    W(ul_close())
    W(ability("Battle Hunger", slug="axe_battle_hunger"))
    W(ul_open())
    W(li("Movement Slow increased from 15/20/25/30% to 18/22/26/30%", b([15, 20, 25, 30], [18, 22, 26, 30])))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 20 Talent Counter Helix Damage increased from +25 to +30", b(25, 30)))
    W(ul_close())

    # Bane
    W(hero_header("Bane"))
    W(ability("Enfeeble", slug="bane_enfeeble"))
    W(ul_open())
    W(li("Cooldown decreased from 28/21/14/7s to 22/17/12/7s", b([28, 21, 14, 7], [22, 17, 12, 7], l=True)))
    W(ul_close())

    # Batrider
    W(hero_header("Batrider"))
    W(ul_open())
    W(li("Base movement speed decreased from 330 to 320", b(330, 320)))
    W(ul_close())
    W(facet_change("batrider_buff_on_displacement",
        old_desc=f"Batrider gains Move Speed and Spell Amplification when displacing enemies. {inline_note('After using an ability or item on an enemy hero that applies a forced movement effect, gain bonus movement speed and spell amplification. Does not stack.')}",
        new_desc=["Firefly also sets Batrider on fire. He's burning away 2% of his max health per second, but gains increasingly bigger bonuses to Movement Speed and Spell Amplification over the duration. Max Movement Speed Bonus: 25/30/35/40%. Max Spell Amplification Bonus: 20%.",
                  "Max bonus values are reached at the end of Firefly's duration and don't linger after. Bonuses increase and self-burn damage are applied every 0.1s. Self-burn damage does not increase over time. Self-burn damage is magical and non-lethal."],
        new_ability="batrider_firefly"))
    W(facet_change("batrider_arsonist",
        old_desc="Sticky Napalm deals damage to structures.",
        new_desc=["Increases the max level of Sticky Napalm to 5. Level 5 Sticky Napalm causes every attack to apply 1 stack of Sticky Napalm.",
                  "Number of times +2 All Attributes can be skilled decreased from 7 to 6"],
        old_ability="batrider_sticky_napalm",
        new_ability="batrider_sticky_napalm"))
    W(ability("Sticky Napalm", slug="batrider_sticky_napalm"))
    W(ul_open())
    W(li("Now applies 2 stacks on cast", t("NEW")))
    W(li("Aghanim's Shard upgrade reworked: Removes the 20 stack limit and allows Sticky Napalm to deal 35% of its damage to buildings", t("REWORK")))
    W(li("Stack limit increased from 10 to 20", b(10, 20)))
    W(li("All per-stack values are halved", t("REWORK"), extra=inline_note("Application Damage and Turn Rate neither halved nor doubled<br>Damage per stack decreased from 5/10/15/20 to 2.5/5/7.5/10 — " + b([5, 10, 15, 20], [2.5, 5, 7.5, 10]) + "<br>Movement Slow per stack decreased from 1.5/3/4.5/6% to 0.75/1.5/2.25/3% — " + b([1.5, 3, 4.5, 6], [0.75, 1.5, 2.25, 3]))))
    W(ul_close())
    W(ability("Flaming Lasso", slug="batrider_flaming_lasso"))
    W(ul_open())
    W(li("No longer upgraded with Aghanim's Shard", t("DEL")))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 25 Talent Sticky Napalm stacks applied by Flamebreak increased from 2 to 4", b(2, 4)))
    W(li("Level 25 Talent Sticky Napalm Damage decreased from +20 to +10", b(20, 10)))
    W(ul_close())

    # Beastmaster
    W(hero_header("Beastmaster"))
    W(ul_open())
    W(li("Base Agility decreased from 22 to 19", b(22, 19), extra=inline_note("Damage at level 1 decreased by 1 (from 53–57 to 52–56)")))
    W(ul_close())
    W(ability("Drums of Slom", slug="beastmaster_drums_of_slom"))
    W(ul_open())
    W(li("Stacks granted upon using Primal Roar decreased from 10/15/20 to 10", b([10, 15, 20], 10)))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 15 Talent Inner Beast Attack Speed increased from +10 to +15", b(10, 15)))
    W(ul_close())

    # Bloodseeker
    W(hero_header("Bloodseeker"))
    W(facet_header("bloodseeker_bloodrush"))
    W(ul_open())
    W(li("Removed", t("DEL")))
    W(ul_close())
    W(new_facet("bloodseeker_old_blood",
        desc=f"Replaces 15/20/25/30% Spell Amplification with 10/15/20/25% base damage amplification. The ability now also silences the target and can be cast on enemies. Decreases Cast Range from 800 to 400. Increases Mana Cost from 0 to 60. {inline_note("Level 20 Talent that reduces Bloodrage's Max Health damage doesn't affect enemy casts. Aghanim's Scepter upgrade also affects only Bloodseeker and doesn't provide bonus damage to enemies")}"))
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 10 Talent +25 Bloodrage Attack Speed replaced with +175 Health", t("SWAP")))
    W(li("Level 10 Talent +15% Bloodrage Spell Amplification replaced with +15% Bloodrage Base Damage Amp", t("SWAP"), facet="bloodseeker_old_blood"))
    W(ul_close())

    # Bounty Hunter
    W(hero_header("Bounty Hunter"))
    W(ability("Friendly Shadow", slug="bounty_hunter_wind_walk_ally"))
    W(ul_open())
    W(li("Ally Fade Time decreased from 1.0s to 0.5s", b(1, 0.5, l=True)))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 10 Talent Damage increased from +20 to +25", b(20, 25)))
    W(ul_close())

    # Brewmaster
    W(hero_header("Brewmaster"))
    W(ability("Thunder Clap", slug="brewmaster_thunder_clap"))
    W(ul_open())
    W(li("Cast Point improved from 0.4s to 0.35s", b(0.4, 0.35, l=True)))
    W(li("Cooldown rescaled from 16/15/14/13s to 18/16/14/12s", b([16, 15, 14, 13], [18, 16, 14, 12], l=True)))
    W(li("Damage increased from 75/150/225/300 to 80/160/240/320", b([75, 150, 225, 300], [80, 160, 240, 320])))
    W(ul_close())
    W(ability("Cinder Brew", slug="brewmaster_cinder_brew"))
    W(ul_open())
    W(li("Cooldown decreased from 22/19/16/13s to 19/17/15/13s", b([22, 19, 16, 13], [19, 17, 15, 13], l=True)))
    W(ul_close())
    W(ability("Primal Split", slug="brewmaster_primal_split"))
    W(ability("Earth Brewling", slug="brewmaster_earth_unit", icon_url="../icons/units/brewmaster_earth_unit.png"))
    W(ul_open())
    W(li("Attack Damage increased from 20/50/80 to 25/60/95", b([20, 50, 80], [25, 60, 95]), extra=inline_note("From 15–25/45–55/75–85 to 20–30/55–65/90–100")))
    W(li("Demolish Bonus Building Damage decreased from 80/140/200 to 50/100/150", b([80, 140, 200], [50, 100, 150])))
    W(ul_close())
    W(ability("Storm Brewling", slug="brewmaster_storm_unit", icon_url="../icons/units/brewmaster_storm_unit.png"))
    W(ul_open())
    W(li("Wind Walk Bonus Movement Speed increased from 20/30/40% to 25/35/45%", b([20, 30, 40], [25, 35, 45])))
    W(li("Cyclone now deals 75 damage when the target unit lands", t("NEW")))
    W(ul_close())
    W(ability("Fire Brewling", slug="brewmaster_fire_unit", icon_url="../icons/units/brewmaster_fire_unit.png"))
    W(ul_open())
    W(li("Permanent Immolation radius increased from 220 to 250", b(220, 250)))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 20 Talent Attack Speed increased from +100 to +110", b(100, 110)))
    W(ul_close())

    # Bristleback
    W(hero_header("Bristleback"))
    W(facet_header("bristleback_seeing_red"))
    W(ul_open())
    W(li("Warpath: Vision cone increased from 90 to 110 degrees", b(90, 110)))
    W(ul_close())
    W(ability("Viscous Nasal Goo", slug="bristleback_viscous_nasal_goo"))
    W(ul_open())
    W(li("Base Armor Loss decreased from 2/2/3/3 to 1.5/2/2.5/3", b([2, 2, 3, 3], [1.5, 2, 2.5, 3])))
    W(li("Base Movement Slow decreased from 15% to 10%", b(15, 10)))
    W(ul_close())
    W(ability("Quill Spray", slug="bristleback_quill_spray"))
    W(ul_open())
    W(li("Added an auto-cast. Right-click the ability to make Bristleback automatically cast it whenever it's possible", t("QoL")))
    W(ul_close())

    # Broodmother
    W(hero_header("Broodmother"))
    W(ability("Spider's Milk", slug="broodmother_spiders_milk"))
    W(ul_open())
    W(li("Buff is no longer dispellable", t("BUFF")))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 15 Talent -5s Spin Web Charge Restore Time replaced with +12 Incapacitating Bite Attack Bonus", t("SWAP")))
    W(li("Level 20 Talent +12 Incapacitating Bite Attack Bonus replaced with -6s Spin Web Charge Restore Time", t("SWAP")))
    W(li("Level 10 Talent Spider's Milk Hero Health as heal increased from +0.5% to +1.5%", b(0.5, 1.5)))
    W(ul_close())

    # Centaur Warrunner
    W(hero_header("Centaur Warrunner"))
    W(facet_header("centaur_counter_strike"))
    W(ul_open())
    W(li("Double Edge: Now also counts non-hero damage taken from enemies", t("NEW")))
    W(ul_close())
    W(ability("Double Edge", slug="centaur_double_edge"))
    W(ul_open())
    W(li("Cast Range increased from 150 to 175", b(150, 175)))
    W(ul_close())

    # Chaos Knight
    W(hero_header("Chaos Knight"))
    W(facet_header("chaos_knight_cloven_chaos"))
    W(ul_open())
    W(li("Chaos Bolt: Bounce range increased from 60% of cast range to 70%", b(60, 70)))
    W(ul_close())
    W(ability("Chaos Bolt", slug="chaos_knight_chaos_bolt"))
    W(ul_open())
    W(li("Maximum Damage increased from 150/230/310/390 to 155/240/325/410", b([150, 230, 310, 390], [155, 240, 325, 410])))
    W(ul_close())

    # Chen
    W(hero_header("Chen"))
    W(ul_open())
    W(li("Base damage increased by 2", bstat_h("Chen", "AttackDamageMin", "7.38c", 2), extra=note_box(hero="Chen", field="AttackDamageMin", before_patch="7.38c") + inline_note("Damage at level 1 increased from 46–56 to 48–58")))
    W(ul_close())
    W(ability("Holy Persuasion", slug="chen_holy_persuasion"))
    W(ul_open())
    W(li("Existing units now receive the benefits of Chen leveling up or improving Holy Persuasion (normal ability points or talents) immediately; creeps maintain their percentage of health", t("NEW")))
    W(li("Bonus Damage increased from 2/7/11/15 to 4/8/12/16", b([2, 7, 11, 15], [4, 8, 12, 16])))
    W(li("No longer upgraded with Aghanim's Scepter", t("DEL")))
    W(ul_close())
    W(ability("Divine Favor", slug="chen_divine_favor"))
    W(ul_open())
    W(li("Now Chen's teleporting units also receive the buff when this ability is cast on Chen himself", t("NEW")))
    W(ul_close())
    W(ability("Hand of God", slug="chen_hand_of_god"))
    W(ul_open())
    W(li("Aghanim's Scepter: Reduces cooldown by 40s. Hand of God becomes a channeled spell. After the initial heal, Chen can keep channeling the ability for up to 6 seconds to grant Debuff Immunity with 60% Magic Resistance to all allied units within 800 radius with the exception of himself. This effect also triples the Hand of God's heal over time for all units within the Debuff Immunity radius", t("NEW"), extra=inline_note("Channel Radius can be increased with AoE Bonuses")))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 20 Talent -30s Hand of God Cooldown replaced with +20% Divine Favor Heal Amplification", t("SWAP")))
    W(li("Level 15 Talent Holy Persuasion Damage increased from +12 to +14", b(12, 14)))
    W(li("Level 20 Talent Holy Persuasion Minimum Health increased from +1200 to +1300", b(1200, 1300)))
    W(ul_close())

    # Clinkz
    W(hero_header("Clinkz"))
    W(ability("Burning Army", slug="clinkz_burning_army"))
    W(ul_open())
    W(li("Cooldown decreased from 80s to 70s", b(80, 70, l=True)))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 15 Talent Attack Range decreased from +75 to +60", b(75, 60)))
    W(ul_close())

    # Clockwerk
    W(hero_header("Clockwerk"))
    W(new_facet("rattletrap_junk_mail",
        desc="Clockwerk gains an ability to self-cast Chainmail item to consume it. Each consumed Chainmail provides him with +4 Armor. Number of stacks is unlimited"))
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 20 Talent +75 Rocket Flare Damage replaced with +70 Power Cogs Mana Burn", t("SWAP")))
    W(ul_close())

    # Crystal Maiden
    W(hero_header("Crystal Maiden"))
    W(facet_header("crystal_maiden_arcane_overflow"))
    W(ul_open())
    W(li("Arcane Aura: Now also restores a portion of mana to Crystal Maiden herself", t("NEW")))
    W(li("Arcane Aura: Allied mana restoration decreased from 25% to 15%", b(25, 15)))
    W(li("Arcane Aura: Activation no longer interrupts movement", t("BUFF")))
    W(ul_close())

    # Dark Seer
    W(hero_header("Dark Seer"))
    W(ul_open())
    W(li("Agility gain decreased from 1.8 to 1.5", b(1.8, 1.5)))
    W(ul_close())
    W(ability("Normal Punch", slug="dark_seer_normal_punch"))
    W(ul_open())
    W(li("Cooldown increased from 9s to 10s", b(9, 10, l=True)))
    W(ul_close())

    # Dark Willow
    W(hero_header("Dark Willow"))
    W(ability("Pixie Dust", slug="dark_willow_pixie_dust"))
    W(ul_open())
    W(li("Bonus Health Regen increased from 100% to 150%", b(100, 150)))
    W(li("Bonus Mana Regen increased from 100% to 150%", b(100, 150)))
    W(ul_close())
    W(ability("Shadow Realm", slug="dark_willow_shadow_realm"))
    W(ul_open())
    W(li("Cooldown decreased from 22/20/18/16s to 21/19/17/15s", b([22, 20, 18, 16], [21, 19, 17, 15], l=True)))
    W(ul_close())

    # Dawnbreaker
    W(hero_header("Dawnbreaker"))
    W(ul_open())
    W(li("Base damage decreased by 5", bstat_h("Dawnbreaker", "AttackDamageMin", "7.38c", -5), extra=note_box(hero="Dawnbreaker", field="AttackDamageMin", before_patch="7.38c") + inline_note("Damage at level 1 decreased from 54–58 to 49–53")))
    W(ul_close())
    W(facet_header("dawnbreaker_blaze"))
    W(ul_open())
    W(li("Starbreaker: Now will grant the attack speed buff even if Starbreaker was interrupted", t("BUFF")))
    W(ul_close())
    W(ability_change(
        old=dict(
            name="Break of Dawn",
            slug="dawnbreaker_break_of_dawn",
            innate=True,
            desc=["Whenever the sun comes out, Dawnbreaker reveals the whole map to allies for 4 seconds."],
        ),
        new=dict(
            name="Break of Dawn",
            slug="dawnbreaker_break_of_dawn",
            innate=True,
            desc=["Whenever the sun comes out, Dawnbreaker gains 25% bonus base damage and 20% bonus vision that decreases throughout the course of the day, down to 0% at night."],
        ),
        summary="Innate reworked.",
        tag="rework",
    ))
    W(ability("Starbreaker", slug="dawnbreaker_fire_wreath"))
    W(ul_open())
    W(li("Aghanim's Shard upgrade now also destroys trees in front of Dawnbreaker", t("NEW")))
    W(ul_close())

    # Dazzle
    W(hero_header("Dazzle"))
    W(ability("Shallow Grave", slug="dazzle_shallow_grave"))
    W(ul_open())
    W(li("Cast Range rescaled from 700/800/900/1000 to 900", b([700, 800, 900, 1000], 900)))
    W(li("Duration increased from 3.5/4/4.5/5s to 4/4.5/5/5.5s", b([3.5, 4, 4.5, 5], [4, 4.5, 5, 5.5])))
    W(li("Heal Amplification per 10% missing increased from 2/4/6/8% to 3/5/7/9%", b([2, 4, 6, 8], [3, 5, 7, 9])))
    W(ul_close())

    # Death Prophet
    W(hero_header("Death Prophet"))
    W(ability("Crypt Swarm", slug="death_prophet_carrion_swarm"))
    W(ul_open())
    W(li("Damage increased from 85/165/245/325 to 100/175/250/325", b([85, 165, 245, 325], [100, 175, 250, 325])))
    W(ul_close())
    W(ability("Silence", slug="death_prophet_silence"))
    W(ul_open())
    W(li("Projectile Speed increased from 1200 to 1400", b(1200, 1400)))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 15 Talent Silence AoE increased from +75 to +100", b(75, 100)))
    W(ul_close())

    # Disruptor
    W(hero_header("Disruptor"))
    W(facet_header("disruptor_thunderstorm"))
    W(ul_open())
    W(li("Thunder Strike: Now also increases slow duration from 0.4s to 0.8s", b(0.4, 0.8)))
    W(ul_close())
    W(facet_header("disruptor_line_walls"))
    W(ul_open())
    W(li("Fixed an error that displayed incorrect wall length in tooltips and description", t("QoL"), extra=inline_note("It used to show Kinetic Field's 350 radius, but the actual length is 1200")))
    W(ul_close())
    W(new_facet("disruptor_conduit",
        desc=["Increases the max level of Electromagnetic Repulsion to 4, improves with Static Storm.",
              "Electromagnetic Repulsion can be activated, targeting allied heroes or self. Manual cast deals damage equal to 10% of Disruptor's current health and sets ability on 26/20/14/8s cooldown. Cast Range: 600. Mana Cost: 50."]))
    W(ability("Thunder Strike", slug="disruptor_thunder_strike"))
    W(ul_open())
    W(li("Aghanim's Shard dormant duration decreased from 5s to 4s", b(5, 4)))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 15 Talent +1.5s Static Storm Duration replaced with +60 Static Storm Max DPS", t("SWAP")))
    W(li("Level 20 Talent +0.6s Thunder Strike Slow Duration replaced with +150 Electromagnetic Repulsion Radius/Knockback", t("SWAP")))
    W(li("Level 20 Talent Kinetic Field Duration decreased from +2s to +1.5s", b(2, 1.5)))
    W(ul_close())

    # Doom
    W(hero_header("Doom"))
    W(facet_header("doom_bringer_boost_selling"))
    W(ul_open())
    W(li("Item sell back percentage decreased from 90% to 85%", b(90, 85)))
    W(ul_close())
    W(ability("Doom", slug="doom_bringer_doom"))
    W(ul_open())
    W(li("Mana Cost decreased from 150/225/300 to 150/200/250", b([150, 225, 300], [150, 200, 250], l=True)))
    W(li("Aghanim's Scepter radius increased from 300 to 350", b(300, 350)))
    W(ul_close())

    # Dragon Knight
    W(hero_header("Dragon Knight"))
    W(facet_header("dragon_knight_frost_dragon"))
    W(ul_open())
    W(li("Wyrm's Wrath: Instead of reducing Healing, Health Regen, Lifesteal, and Spell Lifesteal by 14/21/28/35%, now reduces Health Restoration by 14/21/28/35%", t("NERF"), extra=inline_note("Health Restoration does not reduce incoming healing (it does since 7.41): the healing cut is gone")))
    W(ul_close())

    # Drow Ranger
    W(hero_header("Drow Ranger"))
    W(ability("Frost Arrows", slug="drow_ranger_frost_arrows"))
    W(ul_open())
    W(li("Aghanim's Scepter instead of reducing Healing, Health Regen, Lifesteal, and Spell Lifesteal by 10% per stack, now reduces Health Restoration by 10% per stack", t("NERF"), extra=inline_note("Health Restoration does not reduce incoming healing (it does since 7.41): the healing cut is gone")))
    W(ul_close())
    W(ability("Glacier", slug="drow_ranger_glacier"))
    W(ul_open())
    W(li("On-cast knockback distance increased from 175 to 225", b(175, 225)))
    W(ul_close())

    # Earthshaker
    W(hero_header("Earthshaker"))
    W(new_facet("earthshaker_reverberating_ridge",
        desc=f"Enemy heroes stunned by Fissure emit an echo to each nearby unit within a 400 radius, dealing 60% of Echo Slam's current echo damage. {inline_note("It's equal to 54/60/66 damage, plus 30 with level 20 talent")}"))
    W(facet_header("earthshaker_tectonic_buildup"))
    W(ul_open())
    # by hero level, Echo Slam taken at 6 / 12 / 18 (owner 2026-10-27: a formula table, buff or nerf — not REWORK)
    W(li_formula("Aftershock: Radius increase rescaled", "+50 with every 10 hero levels", "+40 with every level of Echo Slam",
                 lambda L: 50 * (L // 10), lambda L: 40 * (0 if L < 6 else min(3, (L - 6) // 6 + 1)),
                 levels=[1, 6, 10, 12, 18, 20, 30], label="Hero level", value_fmt="+{:g}",
                 inline_note_text="Echo Slam taken at hero levels 6, 12 and 18"))
    W(ul_close())
    W(subgroup("Abilities"))
    W(ability_change(
        summary="Now is an innate ability.",
        tag="rework",
        old=dict(
            name="Spirit Cairn",
            innate=True,
            desc=[
                "When Earthshaker dies, a 75 radius fissure is created where he died. This fissure blocks movement and allows Earthshaker to continue to gain experience around it. It remains until Earthshaker respawns.",
            ],
        ),
        new=dict(
            name="Slugger",
            slug="earthshaker_slugger",
            innate=True,
            desc=[
                "Enemies killed with Enchant Totem or Earthshaker's other abilities are sent flying, dealing damage to enemies they hit. "
                + inline_note("Almost no values were changed, still improves with Echo Slam"),
            ],
        ),
        rows_first=lambda: [
            # the card's summary says it, its note is in the card: the row stays hidden for the weights
            li("Now is an innate ability", t("REWORK"), covered=True),
            li("Damage (Creep Death) decreased from 40/60/80/100 to 30/45/60/75", b([40, 60, 80, 100], [30, 45, 60, 75])),
        ]))
    W(ability("Aftershock", slug="earthshaker_aftershock"))
    W(ul_open())
    W(li("Radius decreased from 350 to 300", b(350, 300)))
    W(ul_close())
    W(ability("Echo Slam", slug="earthshaker_echo_slam"))
    W(ul_open())
    W(li("Echo Damage decreased from 90/110/130 to 90/100/110", b([90, 110, 130], [90, 100, 110])))
    W(ul_close())

    # Elder Titan
    W(hero_header("Elder Titan"))
    W(facet_header("elder_titan_deconstruction"))
    W(ul_open())
    W(li("Natural Order: Armor Reduction per second decreased from 1 to 0.8", b(1, 0.8)))
    W(li("Natural Order: Magic Resistance Reduction per second decreased from 1% to 0.8%", b(1, 0.8)))
    W(ul_close())
    W(ability("Astral Spirit", slug="elder_titan_ancestral_spirit"))
    W(ul_open())
    W(li("Astral Spirit no longer automatically rejoins Elder Titan on collision with him. Now requires the duration to run out or the Return ability to be cast", t("QoL")))
    W(ul_close())

    # Ember Spirit
    W(hero_header("Ember Spirit"))
    W(facet_header("ember_spirit_chain_gang"))
    W(ul_open())
    W(li("Searing Chains: Number of bonus units increased from 1 to 2", b(1, 2)))
    W(li("Searing Chains: Unit Count increased from 3 to 4", b(3, 4)))
    W(ul_close())

    # Enchantress
    W(hero_header("Enchantress"))
    W(facet_header("enchantress_spellbound"))
    W(ul_open())
    W(li("Enchant: Attack Range Bonus increased from 60/120/180/240 to 100/150/200/250", b([60, 120, 180, 240], [100, 150, 200, 250])))
    W(ul_close())
    W(ability("Impetus", slug="enchantress_impetus"))
    W(ul_open())
    W(li("Mana Cost rescaled from 50 to 40/45/50/55", b(50, [40, 45, 50, 55], l=True)))
    W(ul_close())

    # Enigma
    W(hero_header("Enigma"))
    W(ability("Demonic Summoning", slug="enigma_demonic_conversion"))
    W(ul_open())
    W(li("Eidolon Damage rescaled from 20/28/38/47 to 16/27/38/49", b([20, 28, 38, 47], [16, 27, 38, 49])))
    W(ul_close())

    # Faceless Void
    W(hero_header("Faceless Void"))
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 10 Talent Time Dilation DPS per cooldown increased from +7 to +9", b(7, 9)))
    W(li("Level 15 Talent Time Lock Damage increased from +30 to +35", b(30, 35)))
    W(li("Level 20 Talent Time Walk Cooldown Reduction increased from 1s to 1.25s", b(1, 1.25)))
    W(li("Level 20 Talent Attack Speed During Chronosphere/Time Zone increased from +80 to +100", b(80, 100)))
    W(ul_close())

    # Grimstroke
    W(hero_header("Grimstroke"))
    W(facet_change("grimstroke_fine_art",
        old_desc="Stroke of Fate can now be vector targeted to manipulate the ink's travel path.",
        new_desc="Grimstroke launches a mirrored curved stroke from his free hand. Each enemy can take damage only from one stroke but still contributes to bonus damage accumulation for both.",
        old_ability="grimstroke_dark_artistry",
        new_ability="grimstroke_dark_artistry"))
    W(ability("Stroke of Fate", slug="grimstroke_dark_artistry"))
    W(ul_open())
    W(li("20/30/40/50 bonus damage per unit replaced with separate values for heroes and creeps: 20/40/60/80 per hero and 10/20/30/40 per creep", t("REWORK"), extra=inline_note("Illusions count as creeps")))
    W(li("Point Vector Target behavior, previously exclusive to Fine Art facet, is now enabled by default", t("NEW")))
    W(ul_close())
    W(ability("Soulbind", slug="grimstroke_soul_chain"))
    W(ul_open())
    W(li("If the debuff ends on the primary target early due to status resistance, it will also be destroyed on the secondary target", t("NERF"), extra=inline_note("Previously, the secondary target would still be leashed")))
    W(ul_close())

    # Gyrocopter
    W(hero_header("Gyrocopter"))
    W(ul_open())
    W(li("Base Armor decreased by 1", bstat_h("Gyrocopter", "ArmorPhysical", "7.38c", -1), extra=note_box(hero="Gyrocopter", field="ArmorPhysical", before_patch="7.38c")))
    W(ul_close())
    W(facet_header("gyrocopter_afterburner"))
    W(ul_open())
    W(li("Rocket Barrage: Movespeed Duration increased from 4s to 4.5s", b(4, 4.5)))
    W(ul_close())

    # Hoodwink
    W(hero_header("Hoodwink"))
    W(facet_header("hoodwink_hunter"))
    W(ul_open())
    W(li("Scurry: No longer increases Buff Duration to 3.5/4/4.5/5s", t("DEL")))
    W(ul_close())
    W(ability("Acorn Shot", slug="hoodwink_acorn_shot"))
    W(ul_open())
    W(li("Mana Cost decreased from 85/90/95/100 to 70/80/90/100", b([85, 90, 95, 100], [70, 80, 90, 100], l=True)))
    W(ul_close())
    W(ability("Scurry", slug="hoodwink_scurry"))
    W(ul_open())
    W(li("Buff Duration increased from 2/2.5/3/3.5s to 3.5/4/4.5/5s", b([2, 2.5, 3, 3.5], [3.5, 4, 4.5, 5])))
    W(ul_close())

    # Huskar
    W(hero_header("Huskar"))
    W(ability("Inner Fire", slug="huskar_inner_fire"))
    W(ul_open())
    W(li("Aghanim's Shard Movement Slow increased from 40% to 50%", b(40, 50)))
    W(ul_close())

    # Invoker
    W(hero_header("Invoker"))
    W(ul_open())
    W(li("Aghanim's Scepter no longer grants +2 levels to facet-centered orb and +1 to the others. Now grants only +1 level to all Orbs", t("REWORK"), extra=inline_note("Additional orb level is moved to the new Level 15 Talent")))
    W(li("Intelligence gain decreased from 4.7 to 4.0", b(4.7, 4)))
    W(li("Base damage increased by 4", bstat_h("Invoker", "AttackDamageMin", "7.38c", 4), extra=note_box(hero="Invoker", field="AttackDamageMin", before_patch="7.38c") + inline_note("Damage at level 1 increased from 35–41 to 39–45")))
    W(ul_close())
    W(facet_header("invoker_quas_focus"))
    W(ability("Quas", slug="invoker_quas", sub=True))
    W(ul_open())
    W(li("No longer gains the second additional level from Aghanim's Scepter", t("DEL")))
    W(ul_close())
    W(ability("Cold Snap", slug="invoker_cold_snap", sub=True))
    W(ul_open())
    W(li("No longer restores mana or health", t("DEL")))
    W(ul_close())
    W(ability_change(
        sub=True,
        summary="Aghanim's upgrade reworked: Shard &rarr; Scepter.",
        tag="rework",
        old=dict(name="Ice Wall", slug="invoker_ice_wall",
                 desc=["Aghanim's Shard: Enemy heroes that stay in Ice Wall for longer than 3s freeze, becoming rooted for 1.5s and taking 300 magic damage. Also increases wall's radial thickness by 40 and length by 160"]),
        new=dict(name="Ice Wall", slug="invoker_ice_wall",
                 desc=[
                     "Aghanim's Scepter: Ice Wall becomes Ice Floe, vector targeted. After a 1.3s delay, the Ice Floe forms from the center of the targeted area, creating a 150 width Ice Floe in its wake. Enemies that stay in it for longer than 2.5 seconds freeze, becoming rooted for 1.5 + (0.1 × Quas) seconds and take (75 + 25 × Quas) magical damage.",
                     f"Cast range: 600. Ice Floe can freeze the same unit multiple times if they leave the floe and enter it again. Staying in the floe would prevent the unit from being rooted again. {inline_note('1.6/1.7/1.8/1.9/2.0/2.1/2.2/2.3/2.4/2.5s root duration and 100/125/150/175/200/225/250/275/300/325 damage')}",
                 ])))
    W(ability_change(
        sub=True,
        summary="Aghanim's upgrade reworked: Scepter &rarr; Shard.",
        tag="rework",
        old=dict(name="Ghost Walk", slug="invoker_ghost_walk",
                 desc=["Aghanim's Scepter: When cast, the effect is also applied to all allied heroes and forge spirits within a 600 radius. Allies and spirits have a 0.5s fade time and 30s duration."]),
        new=dict(name="Ghost Walk", slug="invoker_ghost_walk",
                 desc=["Aghanim's Shard: Increases Slow Radius by 150 and applies Ice Wall's Damage Per Second to all affected enemies."])))
    W(facet_header("invoker_wex_focus"))
    W(ability("Wex", slug="invoker_wex", sub=True))
    W(ul_open())
    W(li("No longer gains the second additional level from Aghanim's Scepter", t("DEL")))
    W(ul_close())
    W(ability("Alacrity", slug="invoker_alacrity", sub=True))
    W(ul_open())
    W(li("No longer provides bonus attack range to Invoker and his controlled units", t("DEL")))
    W(ul_close())
    W(ability("Tornado", slug="invoker_tornado", sub=True))
    W(ul_open())
    W(li_formula("Aghanim's Scepter Twister damage per second rescaled",
                 "120", "50 + 10 × Wex Level",
                 lambda W: 120, lambda W: 50 + 10 * W,
                 levels=list(range(1, 11)), level_prefix='W',
                 value_fmt="{:g}"))
    W(li_formula("Aghanim's Scepter Twister duration changed",
                 "4s", "3s + 0.2s × Quas Level",
                 lambda Q: 4, lambda Q: 3 + 0.2 * Q,
                 levels=list(range(1, 11)), level_prefix='Q',
                 value_fmt="{:g}s"))
    W(li("Aghanim's Scepter Twister spawn interval increased from 300 to 400", b(300, 400, l=True)))
    W(ul_close())
    W(facet_header("invoker_exort_focus"))
    W(ability("Exort", slug="invoker_exort", sub=True))
    W(ul_open())
    W(li("No longer gains the second additional level from Aghanim's Scepter", t("DEL")))
    W(ul_close())
    W(ability("Chaos Meteor", slug="invoker_chaos_meteor", sub=True))
    W(ul_open())
    W(li("No longer has increased size and travel distance", t("DEL")))
    W(ul_close())
    W(ability("Sun Strike", slug="invoker_sun_strike", sub=True))
    W(ul_open())
    W(li("Aghanim's Scepter Cataclysm cooldown increased from 75s to 90s", b(75, 90, l=True)))
    W(ul_close())
    W(ability("Wex", slug="invoker_wex"))
    W(ul_open())
    W(li("Now also grants +1/2/3/4/5/6/7/8/9/10 Attack Speed per instance", t("NEW")))
    W(ul_close())
    W(ability("Exort", slug="invoker_exort"))
    W(ul_open())
    W(li("Attack Damage per instance increased from 1/3/5/7/9/11/13/15/17/19 to 2/4/6/8/10/12/14/16/18/20", b([1, 3, 5, 7, 9, 11, 13, 15, 17, 19], [2, 4, 6, 8, 10, 12, 14, 16, 18, 20])))
    W(ul_close())
    W(ability("Cold Snap", slug="invoker_cold_snap"))
    W(ul_open())
    W(li("Freeze Damage increased by 20", b([8, 16, 24, 32, 40, 48, 56, 64, 72, 80], [28, 36, 44, 52, 60, 68, 76, 84, 92, 100]), extra=inline_note("From 8/16/24/32/40/48/56/64/72/80 to 28/36/44/52/60/68/76/84/92/100")))
    W(ul_close())
    W(ability("Sun Strike", slug="invoker_sun_strike"))
    W(ul_open())
    W(li_formula("Damage decreased",
                 "150 + 50 × Exort Level", "125 + 50 × Exort Level",
                 lambda E: 150 + 50 * E, lambda E: 125 + 50 * E,
                 levels=list(range(1, 11)), level_prefix='E',
                 value_fmt="{:g}"))
    W(ul_close())
    W(ability("Forge Spirit", slug="invoker_forge_spirit"))
    W(ul_open())
    W(li("Duration rescaled from 10/20/30/40/50/60/70/80/90/100s to 24/30/36/42/48/54/60/66/72/78s", b([10, 20, 30, 40, 50, 60, 70, 80, 90, 100], [24, 30, 36, 42, 48, 54, 60, 66, 72, 78])))
    W(ul_close())
    W(ability("Ice Wall", slug="invoker_ice_wall"))
    W(ul_open())
    W(li_formula("Damage per second rescaled",
                 "8 × Exort Level", "25 + 5 × Exort Level",
                 lambda E: 8 * E, lambda E: 25 + 5 * E,
                 levels=list(range(1, 11)), level_prefix='E',
                 value_fmt="{:g}"))
    W(li("Wall Width now supports AoE bonuses again", t("NEW")))
    W(li("Damage interval improved from 1s to 0.5s", b(1, 0.5, l=True)))
    W(li("The damage per second interval is now based on an individual unit gaining the debuff, rather than on an interval for the entire wall. As a result, the first damage instance is now applied instantly", t("BUFF")))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 15 Talent -4s Sun Strike Cooldown replaced with +1 Facet Orb Level", t("SWAP")))
    W(li("Level 20 Talent Alacrity Damage/Speed increased from +30 to +35", b(30, 35)))
    W(ul_close())

    # Io
    W(hero_header("Io"))
    W(subgroup("Abilities"))
    W(ability_change(
        summary="New innate ability.",
        tag="new",
        old=dict(
            name="Sight Seer",
            slug="wisp_sight_seer",
            innate=True,
            desc=[
                "Io's team takes <b>1</b>s less to channel Watchers. When a Watcher is under their control, its vision radius is increased by <b>300</b>.",
            ],
        ),
        new=dict(
            name="Wellspring",
            slug="wisp_essence_conduction",
            innate=True,
            desc=[
                "Io regenerates from consumables 2x faster.",
                "Applies to Healing Salve, Tango, Clarity, Bottle, Urn of Shadows, Spirit Vessel, Pollywog Charm, and Mana Draught. Total amount restored remains the same.",
            ],
        )))
    W(ability("Spirits", slug="wisp_spirits"))
    W(ul_open())
    W(li("Aghanim's Scepter Movement Slow increased from 15% to 25%", b(15, 25)))
    W(ul_close())
    W(ability("Relocate", slug="wisp_relocate"))
    W(ul_open())
    W(li("Cooldown decreased from 100/90/80s to 90/80/70s", b([100, 90, 80], [90, 80, 70], l=True)))
    W(ul_close())

    # Jakiro
    W(hero_header("Jakiro"))
    W(ability("Liquid Frost", slug="jakiro_liquid_ice"))
    W(ul_open())
    W(li("Bonus Damage rescaled from 12/18/24/30 to 8/16/24/32", b([12, 18, 24, 30], [8, 16, 24, 32])))
    W(ul_close())
    W(ability("Macropyre", slug="jakiro_macropyre"))
    W(ul_open())
    W(li("Linger duration decreased from 2s to 1s", b(2, 1)))
    W(li("Aghanim's Scepter no longer increases flame width by 70", t("DEL")))
    W(ul_close())

    # Juggernaut
    W(hero_header("Juggernaut"))
    W(ability("Blade Fury", slug="juggernaut_blade_fury"))
    W(ul_open())
    W(li("Damage tick interval is no longer based on Juggernaut's attack speed and has been changed to 5 ticks per second", t("REWORK")))
    W(li("Damage rescaled from 40/45/50/55 per tick to 80/110/140/170 per second", t("REWORK")))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 20 Talent -3s Blade Fury Cooldown replaced with +90 Blade Fury DPS", t("SWAP")))
    W(ul_close())

    # Keeper of the Light
    W(hero_header("Keeper of the Light"))
    W(facet_header("keeper_of_the_light_facet_recall"))
    W(ul_open())
    W(li("Chakra Magic is now applied only to the teleport target", t("NERF"), extra=inline_note("Movement speed buff is still applied to both Keeper of the Light and the target")))
    W(ul_close())
    W(ability("Spirit Form", slug="keeper_of_the_light_spirit_form"))
    W(ul_open())
    W(li("Cast Range Bonus decreased from 125/250/375 to 100/200/300", b([125, 250, 375], [100, 200, 300])))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 15 Talent Chakra Magic Cooldown Reduction decreased from 3s to 2s", b(3, 2)))
    W(ul_close())

    # Kez
    W(hero_header("Kez"))
    W(ul_open())
    W(li("Base Health Regen increased from 1.0 to 1.5", b(1, 1.5)))
    W(li("Base Attack Speed increased from 100 to 110", b(100, 110)))
    W(ul_close())
    W(facet_header("kez_shadowhawk"))
    W(ul_open())
    W(li("Invis Bonus Crit decreased from 40/60/80/100% to 30/45/60/75%", b([40, 60, 80, 100], [30, 45, 60, 75])))
    W(li("Raven's Veil: Now also increases buff duration from 7/8/9s to 8/9/10s", b([7, 8, 9], [8, 9, 10])))
    W(li("No longer grants cooldown reduction", t("DEL")))
    W(ul_close())
    W(ability("Switch Discipline", slug="kez_switch_weapons"))
    W(ul_open())
    W(li("Katana Discipline now increases damage gained from Agility by 20%", t("REWORK")))
    W(li("Katana Discipline no longer increases damage by 12%", t("DEL")))
    W(ul_close())
    W(ability("Echo Slash", slug="kez_echo_slash"))
    W(ul_open())
    W(li("Cooldown rescaled from 20/18/16/14s to 21/18/15/12s", b([20, 18, 16, 14], [21, 18, 15, 12], l=True)))
    W(li("Bonus Hero Damage decreased from 25/45/65/85 to 20/40/60/80", b([25, 45, 65, 85], [20, 40, 60, 80])))
    W(ul_close())
    W(ability("Grappling Claw", slug="kez_grappling_claw"))
    W(ul_open())
    W(li("Slow now lasts a fixed 0.7/0.8/0.9/1s instead of Kez's travel time", t("REWORK")))
    W(li("Mana Cost decreased from 50 to 40", b(50, 40, l=True)))
    W(li("Cooldown decreased from 16/13/10/7s to 13/11/9/7s", b([16, 13, 10, 7], [13, 11, 9, 7], l=True)))
    W(li("Cast Range decreased from 700/800/900/1000 to 650/750/850/950", b([700, 800, 900, 1000], [650, 750, 850, 950])))
    W(li("Move Slow rescaled from 80% to 70/80/90/100%", b(80, [70, 80, 90, 100])))
    W(li("No longer has lifesteal", t("DEL")))
    W(ul_close())
    W(ability("Kazurai Katana", slug="kez_kazurai_katana"))
    W(ul_open())
    W(li("Now has a reworked active component as a default part of the ability", t("REWORK"), extra=inline_note("Kez impales the target, landing an attack on it and setting its move speed and turn rate to 0 for 0.6s. The target also takes 50% of current Kazurai Katana bleed stacks as burst damage. Cast Range: 200. Mana Cost: 50. Cooldown: 20/15/10/5s<br>This attack can proc attack modifiers similarly to regular attacks. The stacks that would be created by the impale are not added to the burst damage and are added after the effect ends as the usual bleed stack. Previous version did include them in the burst")))
    W(li("Aghanim's Shard reworked: Adds 100% lifesteal off the attack damage dealt on impalement. If the impalement was made from behind (in a 105 degree cone), the slow is replaced with a stun, and the number of Bleed stacks is increased from 50% to 100%", t("REWORK")))
    W(li("Damage per second rescaled from 6/7/8/9% to 5/7/9/11%", b([6, 7, 8, 9], [5, 7, 9, 11])))
    W(li("Duration rescaled from 5/6/7/8s to 7s", b([5, 6, 7, 8], 7), extra=inline_note("Total damage with duration increased from 30/42/56/72% to 35/49/63/77% — " + b([30, 42, 56, 72], [35, 49, 63, 77]))))
    W(li("No longer applies health regen reduction", t("DEL")))
    W(ul_close())
    W(ability("Raptor Dance", slug="kez_raptor_dance"))
    W(ul_open())
    W(li("1s channeling was replaced with a 1s cast time (still cannot be cancelled by Kez)", t("REWORK"), extra=inline_note("It means it won't go on cooldown if the cast is interrupted and it's affected by Cast Speed bonuses (i.e. Yasha and Kaya)")))
    W(li("Strikes count increased from 2/3/4 to 4", b([2, 3, 4], 4)))
    W(li("Base Damage rescaled from 75 to 30/60/90", b(75, [30, 60, 90]), extra=inline_note("Total damage rescaled from 150/225/300 to 120/240/360 — " + b([150, 225, 300], [120, 240, 360]))))
    W(li("Max Health as Damage decreased from 4% to 3%", b(4, 3), extra=inline_note("Total max health damage rescaled from 8/12/16% to 12% — " + b([8, 12, 16], 12))))
    W(li("Lifesteal against illusions now has an 80% penalty, similarly to creep lifesteal penalty", t("NERF")))
    W(ul_close())
    W(ability("Falcon Rush", slug="kez_falcon_rush"))
    W(ul_open())
    W(li("Now also provides 15/30/45/60% Slow Resistance during the buff", t("NEW")))
    W(li("Secondary Attacks Damage decreased from 100% to 45/55/65/75%", b(100, [45, 55, 65, 75])))
    W(li("Cooldown rescaled from 20/18/16/14s to 21/18/15/12s", b([20, 18, 16, 14], [21, 18, 15, 12], l=True)))
    W(li("Rush Range is no longer increased by AoE bonuses", t("DEL")))
    W(ul_close())
    W(ability("Talon Toss", slug="kez_talon_toss"))
    W(ul_open())
    W(li("Now inflicts an attack with True Strike and fixed damage instead of simply dealing physical damage", t("REWORK"), extra=inline_note("This means it can proc and apply attack modifiers, but it also doesn't affect attack immune units (i.e. Ethereal)")))
    W(li("Damage rescaled from 75/125/175/225 to 60/120/180/240", b([75, 125, 175, 225], [60, 120, 180, 240])))
    W(li("Silence Duration increased from 1.75/2/2.25/2.5s to 2/2.25/2.5/2.75s", b([1.75, 2, 2.25, 2.5], [2, 2.25, 2.5, 2.75])))
    W(li("Cooldown decreased from 16/13/10/7s to 13/11/9/7s", b([16, 13, 10, 7], [13, 11, 9, 7], l=True)))
    W(li("No longer has an AoE effect, proccing only on target", t("DEL")))
    W(ul_close())
    W(ability("Shodo Sai", slug="kez_shodo_sai"))
    W(ul_open())
    W(li("Chance to Mark increased from 17% to 18%", b(17, 18)))
    W(li("Mark no longer provides True Strike", t("DEL")))
    W(li("No longer grants bonus stun or critical strike from marks generated by parrying an enemy Hero", t("DEL"), extra=inline_note("As a result, there is no longer a visually distinct mark for being parried")))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 10 Talent +1.5 Mana Regen replaced with +50 Raptor Dance Radius", t("SWAP")))
    W(li("Level 15 Talent Raven's Veil Mark Applies Parry Bonus replaced with +1 Raptor Dance Strike", t("SWAP")))
    W(li("Level 20 Talent +50% Falcon Rush Evasion replaced with Add 50% of Attack Damage to Talon Toss (always uses attack value of Sai discipline)", t("SWAP")))
    W(li("Level 20 Talent Kazurai Katana Damage Per Second decreased from +5% to +4%", b(5, 4)))
    W(ul_close())

    # Kunkka
    W(hero_header("Kunkka"))
    W(facet_header("kunkka_grog"))
    W(ul_open())
    W(li("X Marks the Spot: Upon return, now always applies Ghostship's Admiral's Rum buff to Kunkka himself", t("NEW")))
    W(ul_close())

    # Legion Commander
    W(hero_header("Legion Commander"))
    # the game's text of both patches says how it works now (owner 2026-10-27: "unclear how it works now")
    W(ability_change(
        old=dict(name="Outfight Them!", slug="legion_commander_outfight_them",
                 desc=game_ability_desc("legion_commander_outfight_them", "7.38c")),
        new=dict(name="Outfight Them!", slug="legion_commander_outfight_them",
                 desc=game_ability_desc("legion_commander_outfight_them")),
        summary="Innate reworked.",
        tag="rework",
    ))
    # the card says all three (the header: "shares level with Duel"; the texts: equal or higher level, the numbers) —
    # the rows stay hidden for the weights and filters (docs/agent-rules/patch-tags.md, "Стрелка … уже всё сказала")
    W(ul_open())
    W(li("Now levels up with Duel", t("REWORK"), covered=True))
    W(li("Now applies when attacking enemy heroes that are equal or higher level than you, instead of only higher level enemy heroes", t("BUFF"), covered=True))
    # REWORK on the page, a nerf in the weights: 50% -> 30/40/50/60% and the healing part gone (owner 2026-11-07:
    # "оставить rework, но вообще стоило бы в весах учитывать и как нерф")
    W(li("Instead of increasing Healing, Health Regen, Lifesteal, and Spell Lifesteal by 50%, now increases Health Restoration by 30/40/50/60%", t("REWORK"), covered=True, force_tag="rework nerf"))
    W(ul_close())

    # Leshrac
    W(hero_header("Leshrac"))
    W(facet_header("leshrac_attacks_mana"))
    W(ul_open())
    W(li("No longer improves with Pulse Nova's level", t("REWORK")))
    W(li("Damage as mana restore rescaled from 14/21/28/35% to 25%", b([14, 21, 28, 35], 25)))
    W(ul_close())
    W(ability("Split Earth", slug="leshrac_split_earth"))
    W(ul_open())
    W(li("Aghanim's Shard additional casts decreased from 3 to 2", b(3, 2)))
    W(ul_close())

    # Lich
    W(hero_header("Lich"))
    W(facet_header("lich_frostbound"))
    W(ul_open())
    W(li("Removed", t("DEL")))
    W(ul_close())
    W(new_facet("lich_cryophobia",
        desc=f"Sinister Gaze: Sinister Gaze applies a Evil Eye debuff that will deal additional 10/15/20/25 damage every time Lich deals magic damage to the target, and amplifies received movement slows by 50%. The Evil Eye debuff duration lingers up to 2x the elapsed Sinister Gaze channel duration. {inline_note("Abilities and items that do not proc certain other abilities (Blood Grenade, Radiance, etc.) do not trigger the additional magic damage")}"))
    W(ability("Sinister Gaze", slug="lich_sinister_gaze"))
    W(ul_open())
    W(li("Mana Drain per second increased from 15% to 20%", b(15, 20)))
    W(li("No longer has extended duration on creeps", t("DEL")))
    W(ul_close())
    W(ability("Chain Frost", slug="lich_chain_frost"))
    W(ul_open())
    W(li("Now the orb lingers for 2s if there are no current targets to bounce to. The orb will bounce to a new target if one becomes available within the linger duration", t("NEW")))
    W(li("Bounces can now damage and slow Roshan", t("NEW"), extra=inline_note("Previously only affected Roshan if he was the cast target")))
    W(ul_close())
    W(ability("Ice Spire", slug="lich_ice_spire"))
    W(ul_open())
    W(li("Hero hits to kill decreased from 5 to 4", b(5, 4)))
    W(li("Creep hits to kill decreased from 10 to 8", b(10, 8)))
    W(ul_close())

    # Lifestealer
    W(hero_header("Lifestealer"))
    W(ul_open())
    W(li("Base Strength decreased from 25 to 23", b(25, 23), extra=inline_note("Damage at level 1 decreased by 2 (from 41–47 to 39–45)")))
    W(ul_close())
    W(facet_header("life_stealer_gorestorm"))
    W(ul_open())
    W(li("Infest: Damage over time debuff is now undispellable", t("BUFF")))
    W(ul_close())
    W(ability("Feast", slug="life_stealer_feast"))
    W(ul_open())
    W(li("Heal from Target's Max Health rescaled from 1.5/2/2.5/3% to 2/2.25/2.5/2.75%", b([1.5, 2, 2.5, 3], [2, 2.25, 2.5, 2.75])))
    W(li("Max Health Damage rescaled from 1.5/2/2.5/3% to 2/2.25/2.5/2.75%", b([1.5, 2, 2.5, 3], [2, 2.25, 2.5, 2.75])))
    W(ul_close())
    W(ability("Infest", slug="life_stealer_infest"))
    W(ul_open())
    W(li("Creep Max HP Loss / sec decreased from 2/1/0% to 1.5/0.75/0%", b([2, 1, 0], [1.5, 0.75, 0], l=True)))
    W(ul_close())

    # Lina
    W(hero_header("Lina"))
    W(ability("Combustion", slug="lina_combustion", innate=True))
    W(ul_open())
    W(li("Overheat Damage increased from 10/30/50/70 to 15/35/55/75", b([10, 30, 50, 70], [15, 35, 55, 75])))
    W(ul_close())
    W(ability("Laguna Blade", slug="lina_laguna_blade"))
    W(ul_open())
    W(li("Damage increased from 500/700/900 to 500/750/1000", b([500, 700, 900], [500, 750, 1000])))
    W(ul_close())

    # Lion
    W(hero_header("Lion"))
    W(ability("Finger of Death", slug="lion_finger_of_death"))
    W(ul_open())
    W(li("Cooldown decreased from 140/90/40s to 130/85/40s", b([140, 90, 40], [130, 85, 40], l=True)))
    W(li("Aghanim's Scepter Cooldown increased from 80/50/20s to 90/60/30s", b([80, 50, 20], [90, 60, 30], l=True)))
    W(ul_close())

    # Lone Druid
    W(hero_header("Lone Druid"))
    W(ability("Summon Spirit Bear", slug="lone_druid_spirit_bear"))
    W(ul_open())
    W(li("Gem of True Sight's passive True Sight now works when carried by the Spirit Bear", t("NEW")))
    W(ul_close())

    # Lycan
    W(hero_header("Lycan"))
    W(facet_header("lycan_spirit_wolves"))
    W(ul_open())
    W(li("Summon Wolves: Bonus Health per wolf increased from 60/115/170/225 to 60/120/180/240", b([60, 115, 170, 225], [60, 120, 180, 240])))
    W(ul_close())
    W(ability("Wolf Bite", slug="lycan_wolf_bite"))
    W(ul_open())
    W(li("Now can also be used on allied creep-heroes", t("NEW")))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 20 Talent Shapeshift Duration increased from +6s to +7s", b(6, 7)))
    W(ul_close())

    # Magnus
    W(hero_header("Magnus"))
    W(ability("Shockwave", slug="magnataur_shockwave"))
    W(ul_open())
    W(li("Slow Duration decreased from 0.7/0.8/0.9/1s to 0.4/0.6/0.8/1s", b([0.7, 0.8, 0.9, 1], [0.4, 0.6, 0.8, 1])))
    W(ul_close())
    W(ability("Skewer", slug="magnataur_skewer"))
    W(ul_open())
    W(li("Aghanim's Shard Tree Hit Damage increased from 30 to 40", b(30, 40)))
    W(li("Aghanim's Shard Cliff Hit Damage increased from 125 to 150", b(125, 150)))
    W(ul_close())

    # Marci
    W(hero_header("Marci"))
    W(ul_open())
    W(li("Agility gain increased from 1.8 to 2.2", b(1.8, 2.2), extra=inline_note("Damage gain per level increased from +3.0 to +3.2")))
    W(ul_close())
    W(ability("Dispose", slug="marci_grapple"))
    W(ul_open())
    W(li("Damage rescaled from 75/150/225/300 to 60/150/240/330", b([75, 150, 225, 300], [60, 150, 240, 330])))
    W(ul_close())
    W(ability("Rebound", slug="marci_companion_run"))
    W(ul_open())
    W(li("Mana Cost decreased from 75/90/105/120 to 70/80/90/100", b([75, 90, 105, 120], [70, 80, 90, 100], l=True)))
    W(ul_close())

    # Mars
    W(hero_header("Mars"))
    W(ability("Dauntless", slug="mars_dauntless"))
    W(ul_open())
    W(li("HP Regen per extra enemy increased from 50% to 70%", b(50, 70)))
    W(li("Radius decreased from 900 to 700", b(900, 700)))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 10 Talent Dauntless Regen Per Enemy increased from +10% to +20%", b(10, 20)))
    W(ul_close())

    # Medusa
    W(hero_header("Medusa"))
    W(ability("Mystic Snake", slug="medusa_mystic_snake"))
    W(ul_open())
    W(li("Base Damage decreased from 90/150/210/270 to 90/140/190/240", b([90, 150, 210, 270], [90, 140, 190, 240])))
    W(li("Mana Gain rescaled from 14/15/16/17% to 15%", b([14, 15, 16, 17], 15)))
    W(ul_close())
    W(ability("Gorgon's Grasp", slug="medusa_gorgon_grasp"))
    W(ul_open())
    W(li("Mana Cost increased from 40/60/80/100 to 65/85/105/125", b([40, 60, 80, 100], [65, 85, 105, 125], l=True)))
    W(ul_close())
    W(ability("Stone Gaze", slug="medusa_stone_gaze"))
    W(ul_open())
    W(li("Mana Cost increased from 200 to 250", b(200, 250, l=True)))
    W(ul_close())

    # Meepo
    W(hero_header("Meepo"))
    W(ul_open())
    W(li("Base Armor decreased by 1", bstat_h("Meepo", "ArmorPhysical", "7.38c", -1), extra=note_box(hero="Meepo", field="ArmorPhysical", before_patch="7.38c")))
    W(ul_close())
    W(facet_header("meepo_more_meepo"))
    W(ul_open())
    W(li("Divided We Stand: Clone Stats increased from 85% to 90%", b(85, 90)))
    W(ul_close())

    # Mirana
    W(hero_header("Mirana"))
    W(facet_header("mirana_leaps_and_bounds"))
    W(ul_open())
    W(li("Root Duration increased from 1.1/1.4/1.7/2.0s to 1.5/1.75/2.0/2.25s", b([1.1, 1.4, 1.7, 2.0], [1.5, 1.75, 2.0, 2.25])))
    W(ul_close())

    # Monkey King
    W(hero_header("Monkey King"))
    W(facet_header("monkey_king_wukongs_faithful"))
    W(ul_open())
    W(li("Removed", t("DEL")))
    W(ul_close())
    W(new_facet("monkey_king_transfiguration",
        desc=f"While Wukong's Command is active, Monkey King gains a Changing of the Guard ability which allows him to transform into any one of his soldiers. Upon cast, Monkey King takes the place of the soldier closest to the target location for 1.5s, and leaves another one in his stead. While Transfigured, Monkey King is indistinguishable from other soldiers and invulnerable, but can't issue commands. Cast Point: 0.3s. Mana Cost: 25. Cooldown: 3s {inline_note("Changing of the Guard appears in place of Wukong's Command and starts on a 0.5s cooldown after casting. Can't be cast while rooted and can't target soldiers created by Aghanim's Scepter effect. Monkey King disjoints projectiles upon transformation.<br>The possessed soldier has a small ring visible only to Monkey King and allies. When the effect ends, Monkey King returns and the overtaken soldier's position becomes empty.")}"))
    W(ability("Primal Spring", slug="monkey_king_primal_spring"))
    W(ul_open())
    W(li("Cast Range decreased from 1000 to 800", b(1000, 800)))
    W(ul_close())
    W(ability("Jingu Mastery", slug="monkey_king_jingu_mastery"))
    W(ul_open())
    W(li("Counter Duration decreased from 7/8/9/10s to 5.5/7/8.5/10s", b([7, 8, 9, 10], [5.5, 7, 8.5, 10])))
    W(ul_close())

    # Morphling
    W(hero_header("Morphling"))
    W(ul_open())
    W(li("Strength gain decreased from 3.2 to 2.6", b(3.2, 2.6)))
    W(li("Base Mana Regen decreased from 0.5 to 0", b(0.5, 0)))
    W(ul_close())
    W(ability_group(("Attribute Shift (Agility Gain)", "morphling_morph_agi"), ("Attribute Shift (Strength Gain)", "morphling_morph_str")))
    W(ul_open())
    W(li("Shift Rate decreased from 5/10/15/20 to 4/8/12/16", b([5, 10, 15, 20], [4, 8, 12, 16])))
    W(ul_close())
    W(ability("Morph", slug="morphling_replicate"))
    W(ul_open())
    W(li("Morph Replicate sub-ability cooldown increased from 1s to 2s", b(1, 2, l=True)))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 20 Talent Agility decreased from +20 to +15", b(20, 15)))
    W(ul_close())

    # Muerta
    W(hero_header("Muerta"))
    W(new_facet("muerta_slingshot",
        desc=f"Whenever an enemy is feared, Gunslinger proc chance increases to 1.5x base chance for 5s. Each time Gunslinger procs, the remaining Dead Shot cooldown is reduced by 1s. {inline_note('Also affects charge restoration time')}"))
    W(facet_header("muerta_ofrenda"))
    W(ul_open())
    W(li("Removed", t("DEL")))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 20 Talent 2 Dead Shot Charges replaced with +2s Pierce The Veil Duration", t("SWAP")))
    W(li("Level 25 Talent +25% Magic Resistance replaced with 2 Dead Shot Charges", t("SWAP")))
    W(ul_close())

    # Naga Siren
    W(hero_header("Naga Siren"))
    W(ul_open())
    W(li("Base Agility increased from 21 to 22", b(21, 22), extra=inline_note("Damage at level 1 increased by 1 (from 44–46 to 45–47)")))
    W(ul_close())
    W(facet_header("naga_siren_active_riptide"))
    W(ul_open())
    W(li("No longer reduces enemy status resistance", t("DEL")))
    W(li("Damage increased from 80/140/200/260 to 80/150/220/290", b([80, 140, 200, 260], [80, 150, 220, 290])))
    W(li("Max Movement Speed decreased from 240 to 230", b(240, 230, l=True)))
    W(ul_close())
    W(ability("Ensnare", slug="naga_siren_ensnare"))
    W(ul_open())
    W(li("Aghanim's Scepter now also applies Break to the target", t("NEW")))
    W(ul_close())
    W(ability("Song of the Siren", slug="naga_siren_song_of_the_siren"))
    W(ul_open())
    W(li("Cooldown decreased from 180/140/100s to 160/130/100s", b([180, 140, 100], [160, 130, 100], l=True)))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 25 Talent Ensnare applies Break replaced with +25 Agility", t("SWAP")))
    W(ul_close())

    # Nature's Prophet
    W(hero_header("Nature's Prophet"))
    W(ul_open())
    W(li("Attack Range decreased from 620 to 600", b(620, 600)))
    W(ul_close())
    W(facet_header("furion_ironwood_treant"))
    W(ul_open())
    W(li("Removed", t("DEL")))
    W(ul_close())
    W(new_facet("furion_natures_profit",
        desc=f"Whenever an enemy hero is killed by Nature's Prophet or dies within 750 range of him, 2 seconds later a money tree grows in their place. Each tree spawns 2 gold bags every second, which can be picked up by any hero. Each gold bag grants gold equal to 1.5x of the killed hero's level. Each money tree has a lifespan of 3s {inline_note('Gold bags are created in 200–250 radius from the tree and disappear after 15s of lying on the ground. Gold Bags are automatically picked up by heroes within 50 range from them. Money tree provides 2x Tango healing similarly to Ironwood Tree')}"))
    W(facet_header("furion_soothing_saplings"))
    W(ul_open())
    W(li("Sprout: Healing mechanic reworked. Now enchants all trees in a 1200 AoE around the Sprout. Each enchanted tree emits a 175 radius healing aura. No longer heals buildings", t("REWORK")))
    W(li("Sprout: Heal per second increased from 10/20/30/40 to 14/26/38/50", b([10, 20, 30, 40], [14, 26, 38, 50])))
    W(ul_close())
    W(ability("Sprout", slug="furion_sprout"))
    W(ul_open())
    W(li("Damage decreased from 70/140/210/280 to 70/135/200/265", b([70, 140, 210, 280], [70, 135, 200, 265])))
    W(ul_close())
    W(ability("Teleportation", slug="furion_teleportation"))
    W(ul_open())
    W(li("Barrier decreased from 100/150/200/250 to 70/130/190/250", b([100, 150, 200, 250], [70, 130, 190, 250])))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 15 Talent +100 Teleportation Barrier replaced with +1 Nature's Profit Gold Bags Per Tick", t("SWAP"), facet="furion_natures_profit"))
    W(li("Level 15 Talent +100 Teleportation Barrier replaced with +30% Sprout Heal Per Second", t("SWAP"), facet="furion_soothing_saplings"))
    W(ul_close())

    # Necrophos
    W(hero_header("Necrophos"))
    W(ability("Sadist", slug="necrolyte_sadist"))
    W(ul_open())
    W(li("Mana Regen per kill increased from 3/4.5/6/7.5 to 3.5/5/6.5/8", b([3, 4.5, 6, 7.5], [3.5, 5, 6.5, 8])))
    W(ul_close())
    W(ability("Death Pulse", slug="necrolyte_death_pulse"))
    W(ul_open())
    W(li("Heal increased from 55/80/105/130 to 70/90/110/130", b([55, 80, 105, 130], [70, 90, 110, 130])))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 10 Talent +125 Reaper's Scythe Cast Range replaced with -2.5s Ghost Shroud Cooldown", t("SWAP")))
    W(ul_close())

    # Night Stalker
    W(hero_header("Night Stalker"))
    W(facet_header("night_stalker_voidbringer"))
    W(ul_open())
    W(li("Void: Level 5 now also increases Move Slow from 50% to 60%", b(50, 60)))
    W(li("Void: Level 5 now also increases Attack Slow from 50 to 60", b(50, 60)))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 20 Talent Strength decreased from +20 to +15", b(20, 15)))
    W(ul_close())

    # Nyx Assassin
    W(hero_header("Nyx Assassin"))
    W(ability("Nyxth Sense", slug="nyx_assassin_nyxth_sense", innate=True))
    W(ul_open())
    W(li("Radius increased from 350 to 400", b(350, 400)))
    W(ul_close())
    W(ability("Spiked Carapace", slug="nyx_assassin_spiked_carapace"))
    W(ul_open())
    W(li("Cooldown decreased from 23/18/13/8s to 20/16/12/8s", b([23, 18, 13, 8], [20, 16, 12, 8], l=True)))
    W(ul_close())

    # Ogre Magi
    W(hero_header("Ogre Magi"))
    W(ul_open())
    W(li("Base Strength increased from 23 to 25", b(23, 25), extra=inline_note("Damage at level 1 increased by 2 (from 67–73 to 69–75)")))
    W(ul_close())
    W(ability("Ignite", slug="ogre_magi_ignite"))
    W(ul_open())
    W(li("Slow rescaled from 20/23/26/29% to 25%", b([20, 23, 26, 29], 25)))
    W(ul_close())

    # Omniknight
    W(hero_header("Omniknight"))
    W(ability("Hammer of Purity", slug="omniknight_hammer_of_purity"))
    W(ul_open())
    W(li("Now briefly slows the target's movement speed by 75% for 0.2s", t("NEW")))
    W(li("Now also increases attack range by 75 for the hit", t("NEW")))
    W(li("Mana Cost decreased from 30/35/40/45 to 0", b([30, 35, 40, 45], 0, l=True)))
    W(ul_close())

    # Oracle
    W(hero_header("Oracle"))
    W(ul_open())
    W(li("Attack Range increased from 620 to 625", b(620, 625)))
    W(ul_close())
    W(ability("Prognosticate", slug="oracle_prognosticate"))
    W(ul_open())
    W(li("Now also foretells which power rune will spawn", t("NEW")))
    W(li("Pressing Alt will now display which rune will spawn and a timer before it spawns", t("QoL"), extra=inline_note("Nothing will be shown above the rune spot if the next rune will spawn in the other rune spot")))
    W(ul_close())
    W(ability("Fate's Edict", slug="oracle_fates_edict"))
    W(ul_open())
    W(li("Cast Range rescaled from 500/600/700/800 to 700", b([500, 600, 700, 800], 700)))
    W(ul_close())

    # Outworld Destroyer
    W(hero_header("Outworld Destroyer"))
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 10 Talent Mana decreased from +250 to +200", b(250, 200)))
    W(li("Level 15 Talent Current Mana as Movement Speed decreased from +1% to +0.8%", b(1, 0.8)))
    W(li("Level 20 Talent Sanity's Eclipse Mana Difference Multiplier decreased from +0.2 to +0.15", b(0.2, 0.15)))
    W(ul_close())

    # Pangolier
    W(hero_header("Pangolier"))
    W(facet_header("pangolier_double_jump"))
    W(ul_open())
    W(li("Shield Crash: Min Damage/Barrier Increase increased from 25% to 30%", b(25, 30)))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 15 Talent Shield Crash Barrier Per Hero increased from +80 to +90", b(80, 90)))
    W(ul_close())

    # Phantom Assassin
    W(hero_header("Phantom Assassin"))
    # a basic ability -> the innate: old -> new from the game's texts, as Slugger above (owner 2026-10-27); the header
    # says what it levels with, the card that the values stayed — the row hides
    W(ability_change(
        summary="Now is an innate ability.",
        tag="rework",
        old=dict(name="Blur", slug="phantom_assassin_blur", desc=game_ability_desc("phantom_assassin_blur", "7.38c")),
        new=dict(name="Blur", slug="phantom_assassin_blur", innate=True,
                 desc=game_ability_desc("phantom_assassin_blur")),
        rows_first=lambda: [
            li("Now is an innate ability that improves with Coup de Grace level", t("REWORK"), extra=inline_note("Values were not changed"), covered=True),
            li("No longer dispelled when near enemy Outposts, Watchers or base buildings (other than Towers/Ancient)", t("BUFF")),
            li("Now dispelled when attacking Roshan or enemy Barracks", t("NERF")),
        ]))
    W(ul_open())
    W(li("Aghanim's Shard: Decreases cooldown from 60/55/50/45s to 50/45/40/35s. Any time Phantom Assassin gets a hero kill, her ability cooldowns advance 60% of their max cooldown values", t("NEW")))
    W(ul_close())
    W(ability("Immaterial", slug="phantom_assassin_immaterial"))
    W(ul_open())
    W(li("Now is a basic ability", t("REWORK")))
    _pill_eva = scale_pill("20% + 1% per hero level", lambda H: 20 + H,
                           levels=list(range(1, 16)) + [20, 25, 30], level_prefix='L', value_fmt="{:g}%")
    W(li(f"Bonus Evasion changed from {_pill_eva[0]} to 20/30/40/50%", t("REWORK"), extra=_pill_eva[1]))
    W(ul_close())
    W(ability("Fan of Knives", slug="phantom_assassin_fan_of_knives"))
    W(ul_open())
    W(li("Now granted by Aghanim's Scepter", t("REWORK"), extra=inline_note("Was granted by Aghanim's Shard")))
    W(li("Max Health Damage increased from 28% to 30%", b(28, 30)))
    W(li("Break Duration increased from 3s to 4s", b(3, 4)))
    W(li("Cooldown decreased from 20s to 14s", b(20, 14, l=True)))
    W(ul_close())

    # Phantom Lancer
    W(hero_header("Phantom Lancer"))
    W(ul_open())
    W(li("Base Health Regen increased from 1.5 to 2", b(1.5, 2)))
    W(ul_close())
    W(ability("Spirit Lance", slug="phantom_lancer_spirit_lance"))
    W(ul_open())
    W(li("No longer upgraded with Aghanim's Scepter", t("DEL")))
    W(ul_close())
    W(ability("Phantom Rush", slug="phantom_lancer_phantom_edge"))
    W(ul_open())
    W(li("Aghanim's Scepter: Increases Max Rush Distance by 625. Whenever Phantom Lancer Rushes through enemies, he creates Juxtapose illusions that attack them", t("NEW")))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 20 Talent +300 Phantom Rush Range replaced with +15% Spirit Lance Illusion Damage", t("SWAP")))
    W(ul_close())

    # Phoenix
    W(hero_header("Phoenix"))
    W(facet_header("phoenix_hotspot"))
    W(ul_open())
    W(li("Sun Ray: Max damage/heal increased from 150% to 160%", b(150, 160)))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 20 Talent Supernova Stun Duration increased from +0.5s to +0.6s", b(0.5, 0.6)))
    W(ul_close())

    # Puck
    W(hero_header("Puck"))
    W(facet_header("puck_curveball"))
    W(ul_open())
    W(li("Illusory Orb: Now also makes orb deal 5% of its damage every 0.5s in its damage radius", t("NEW")))
    W(ul_close())

    # Pudge
    W(hero_header("Pudge"))
    W(ability("Rot", slug="pudge_rot"))
    W(ul_open())
    W(li("Aghanim's Scepter instead of reducing Healing, Health Regen, Lifesteal, and Spell Lifesteal by 20%, now reduces Health Restoration by 20%", t("NERF"), extra=inline_note("Health Restoration does not reduce incoming healing (it does since 7.41): the healing cut is gone")))
    W(ul_close())

    # Pugna
    W(hero_header("Pugna"))
    W(facet_header("pugna_rewards_of_ruin"))
    W(ul_open())
    W(li("Spell amplification per destroyed tower increased from 1.25% to 1.5%", b(1.25, 1.5)))
    W(ul_close())
    W(ability("Decrepify", slug="pugna_decrepify"))
    W(ul_open())
    W(li("Cast Range increased from 475/550/625/700 to 550/600/650/700", b([475, 550, 625, 700], [550, 600, 650, 700])))
    W(ul_close())

    # Queen of Pain
    W(hero_header("Queen of Pain"))
    W(facet_header("queenofpain_facet_bondage"))
    W(ul_open())
    W(li("Returning spell damage increased from 15% to 20%", b(15, 20)))
    W(ul_close())
    W(ability("Shadow Strike", slug="queenofpain_shadow_strike"))
    W(ul_open())
    W(li("Movement Slow rescaled from 20/35/50/65% to 25/35/45/55%", b([20, 35, 50, 65], [25, 35, 45, 55])))
    W(ul_close())

    # Razor
    W(hero_header("Razor"))
    W(facet_header("razor_spellamp"))
    W(ul_open())
    W(li("Spell Amp per bonus attack damage increased from 1% to 1.25%", b(1, 1.25)))
    W(ul_close())

    # Riki
    W(hero_header("Riki"))
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 10 Talent Cloak and Dagger Movement Speed increased from +8% to +10%", b(8, 10)))
    W(li("Level 25 Talent Cloak and Dagger Fade Delay Reduction increased from 1s to 1.25s", b(1, 1.25)))
    W(ul_close())

    # Ringmaster
    W(hero_header("Ringmaster"))
    W(ability("Dark Carnival Barker", slug="ringmaster_dark_carnival_souvenirs"))
    W(ul_open())
    W(li("If Ringmaster does not have a Souvenir, he will be granted one upon death (instead of upon respawn)", t("NEW")))
    W(li("Ringmaster will no longer be granted a Souvenir if he has no Souvenirs and dies to a Neutral Creep or Roshan", t("DEL")))
    W(ul_close())
    W(ability("Escape Act", slug="ringmaster_the_box"))
    W(ul_open())
    W(li("Mana Cost increased from 80 to 120", b(80, 120, l=True)))
    W(li("Bonus Movement Speed rescaled from 5/10/15/20% to 0/8/16/24%", b([5, 10, 15, 20], [0, 8, 16, 24])))
    W(ul_close())
    W(ability("Impalement Arts", slug="ringmaster_impalement"))
    W(ul_open())
    W(li("Impact Damage decreased from 75 to 50", b(75, 50)))
    W(ul_close())
    W(ability("Spotlight", slug="ringmaster_spotlight"))
    W(ul_open())
    W(li("Illusion Max Health Loss each second decreased from 50% to 30%", b(50, 30)))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 10 Talent +200 Escape Act Cast Range replaced with +75 Impalement Arts Impact Damage", t("SWAP")))
    W(ul_close())

    # Rubick
    W(hero_header("Rubick"))
    W(ability("Telekinesis", slug="rubick_telekinesis"))
    W(ul_open())
    W(li("Cooldown decreased from 24/21/18/15s to 23/20/17/14s", b([24, 21, 18, 15], [23, 20, 17, 14], l=True)))
    W(ul_close())
    W(ability("Spell Steal", slug="rubick_spell_steal"))
    W(ul_open())
    W(li("Certain spells that are toggleable and do not have a health or mana cost are no longer stealable", t("DEL"), extra=inline_note("This includes Mars' Bulwark, Medusa's Split Shot, Muerta's Gunslinger, and Phantom Lancer's Phantom Rush")))
    W(ul_close())

    # Sand King
    W(hero_header("Sand King"))
    W(facet_group("sand_king_sandshroud", "sand_king_dust_devil"))
    W(ul_open())
    W(li("Removed", t("DEL")))
    W(ul_close())
    W(new_facet("sand_king_obscurity",
        desc=f"When Sand King attacks enemies in Sand Storm, he applies a debuff that blinds the target by 20/30/40/50%. Blind duration: 5s."))
    W(new_facet("sand_king_pinpoint",
        desc=f"Each enemy hero hit by Stinger in innermost radius instantly emits a Caustic Finale explosion that deals 50% less damage. {inline_note("Doesn't apply to Stinger strikes created by Aghanim's Scepter")}"))
    W(ability("Caustic Finale", slug="sandking_caustic_finale"))
    W(ul_open())
    W(li("Base Damage increased from 15/35/55/75 to 20/40/60/80", b([15, 35, 55, 75], [20, 40, 60, 80])))
    W(li("Dying Unit's Max Health as Damage decreased from 4/8/12/16% to 3/7/11/15%", b([4, 8, 12, 16], [3, 7, 11, 15])))
    W(ul_close())
    W(ability("Sand Storm", slug="sandking_sand_storm"))
    W(ul_open())
    W(li("Radius increased from 350/400/450/500 to 425/500/575/650", b([350, 400, 450, 500], [425, 500, 575, 650])))
    W(li("Once again grants invisibility by default (0.7s fade time)", t("NEW")))
    W(ul_close())
    W(ability("Stinger", slug="sandking_scorpion_strike"))
    W(ul_open())
    W(li("Radius rescaled from 225/255/285/315 to 230/250/270/290", b([225, 255, 285, 315], [230, 250, 270, 290])))
    W(li("Bonus Damage rescaled from 35/70/105/140 to 50/75/100/125", b([35, 70, 105, 140], [50, 75, 100, 125])))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 25 Talent 35% Sand Storm Slow and Blind replaced with 45% Sand Storm Slow", t("SWAP")))
    W(li("Level 20 Talent Base/Incremental Radius of Epicenter decreased from +100/12 to +75/7", b([100, 12], [75, 7])))
    W(ul_close())

    # Shadow Demon
    W(hero_header("Shadow Demon"))
    W(ability("Menace", slug="shadow_demon_menace"))
    W(ul_open())
    W(li("Damage amplification per stack increased from 2% to 2.5%", b(2, 2.5)))
    W(ul_close())

    # Shadow Fiend
    W(hero_header("Shadow Fiend"))
    W(facet_header("nevermore_shadowmire"))
    W(ul_open())
    W(li("Shadowraze: Movement Slow per stack increased from 3/6/9/12% to 6/8/10/12%", b([3, 6, 9, 12], [6, 8, 10, 12])))
    W(ul_close())
    W(ability("Necromastery", slug="nevermore_necromastery"))
    W(ul_open())
    W(li("Hero kills now grant 3 souls", b(1, 3)))
    W(ul_close())
    W(ability("Feast of Souls", slug="nevermore_frenzy"))
    W(ul_open())
    W(li("Now additionally provides 5/7/9/11% bonus move speed", t("NEW")))
    W(li("Mana Cost increased from 60 to 60/65/70/75", b(60, [60, 65, 70, 75], l=True)))
    W(li("Duration rescaled from 7.5/8/8.5/9s to 8s", b([7.5, 8, 8.5, 9], 8)))
    W(li("Cooldown increased from 16s to 21s", b(16, 21, l=True)))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 15 Talent Presence Aura Affects Buildings replaced with +2 Presence Armor Reduction", t("SWAP")))
    W(ul_close())

    # Shadow Shaman
    W(hero_header("Shadow Shaman"))
    W(facet_header("shadow_shaman_massive_serpent_ward"))
    W(ul_open())
    W(li("Mass Serpent Ward: Damage multiplier increased from 10x to 12x", b(10, 12), extra=inline_note("Damage increased from 500/850/1200 to 600/1020/1440. Health and Bounty values are still multiplied by 10x — " + b([500, 850, 1200], [600, 1020, 1440]))))
    W(ul_close())
    W(ability("Mass Serpent Ward", slug="shadow_shaman_mass_serpent_ward"))
    W(ul_open())
    W(li("On creation, wards now prioritize the closest enemy hero in their attack range", t("BUFF")))
    W(ul_close())

    # Silencer
    W(hero_header("Silencer"))
    W(facet_group("silencer_irrepressible", "silencer_reverberating_silence"))
    W(ul_open())
    W(li("Removed", t("DEL")))
    W(ul_close())
    W(new_facet("silencer_spread_the_knowledge",
        desc="Increases the max level of Glaives of Wisdom to 5. Level 5 Glaives of Wisdom bounce 1 time to a random target within 450 range. The bounce prioritizes heroes and costs mana just like the original attack."))
    W(ul_open())
    W(li("Number of times +2 All Attributes can be skilled decreased from 7 to 6", b(7, 6)))
    W(ul_close())
    W(new_facet("silencer_oppressive_silence",
        desc="Silencer deals 10/15/20/25% more damage to silenced targets and takes 10/15/20/25% less damage from them. Improves with Global Silence."))
    W(ability("Glaives of Wisdom", slug="silencer_glaives_of_wisdom"))
    W(ul_open())
    W(li("No longer upgraded with Aghanim's Shard", t("DEL")))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 20 Talent 1 Glaives of Wisdom Bounce replaced with +40s Glaives of Wisdom Int Steal Duration", t("SWAP")))
    W(ul_close())

    # Skywrath Mage
    W(hero_header("Skywrath Mage"))
    W(ul_open())
    W(li("Base Intelligence increased from 23 to 25", b(23, 25), extra=inline_note("Damage at level 1 increased by 2 (from 39–49 to 41–51)")))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 10 Talent +0.5x Arcane Bolt Int Multiplier replaced with +125 Arcane Bolt Cast Range", t("SWAP")))
    W(li("Level 25 Talent Arcane Bolt Pierces Spell Immunity replaced with +1.5x Arcane Bolt Int Multiplier", t("SWAP")))
    W(ul_close())

    # Slardar
    W(hero_header("Slardar"))
    W(ul_open())
    W(li("Base Armor decreased by 1", bstat_h("Slardar", "ArmorPhysical", "7.38c", -1), extra=note_box(hero="Slardar", field="ArmorPhysical", before_patch="7.38c")))
    W(ul_close())
    W(ability("Seaborn Sentinel", slug="slardar_seaborn_sentinel"))
    W(ul_open())
    W(li("Bonus Armor increased from 1/2/3/4 to 3/4/5/6", b([1, 2, 3, 4], [3, 4, 5, 6])))
    W(li("Aghanim's Scepter Bonus Armor decreased from 11 to 10", b(11, 10), extra=inline_note("Total Armor bonus with Scepter increased from 12/13/14/15 to 13/14/15/16 — " + b([12, 13, 14, 15], [13, 14, 15, 16]))))
    W(ul_close())

    # Slark
    W(hero_header("Slark"))
    W(ability("Essence Shift", slug="slark_essence_shift"))
    W(ul_open())
    W(li("Duration decreased from 20/40/60/80s to 15/35/55/75s", b([20, 40, 60, 80], [15, 35, 55, 75])))
    W(ul_close())
    W(ability("Depth Shroud", slug="slark_depth_shroud"))
    W(ul_open())
    W(li("Cast Range decreased from 600 to 400", b(600, 400)))
    W(ul_close())

    # Snapfire
    W(hero_header("Snapfire"))
    W(ability("Buckshot", slug="snapfire_buckshot", innate=True))
    W(ul_open())
    W(li("Auto attack bonus damage on non-glancing shots increased from 25% to 30%", b(25, 30)))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 20 Talent +60 Mortimer Kisses Impact Damage replaced with 2 Firesnap Cookie Charges", t("SWAP")))
    W(ul_close())

    # Sniper
    W(hero_header("Sniper"))
    W(ability("Take Aim", slug="sniper_take_aim"))
    W(ul_open())
    W(li("Bonus Attack Range rescaled from 200 to 100/150/200/250", b(200, [100, 150, 200, 250])))
    W(li("While active, Sniper's vision range is increased by 500/750/1000/1250 and his field of view is restricted to a 140 degree cone", t("NEW"), extra=inline_note("He still shares vision with his team")))
    W(li("No longer increases armor", t("DEL")))
    W(ul_close())

    # Spectre
    W(hero_header("Spectre"))
    W(ability("Desolate", slug="spectre_desolate"))
    W(ul_open())
    W(li("Radius decreased from 400 to 350", b(400, 350, l=True)))
    W(ul_close())
    W(ability("Shadow Step", slug="spectre_shadow_step"))
    W(ul_open())
    W(li("Duration rescaled from 5/6/7s to 6s", b([5, 6, 7], 6)))
    W(ul_close())
    W(ability("Haunt", slug="spectre_haunt"))
    W(ul_open())
    W(li("Duration decreased from 7s to 6s", b(7, 6)))
    W(ul_close())

    # Spirit Breaker
    W(hero_header("Spirit Breaker"))
    W(ability_change(
        old=dict(
            name="Planar Pocket",
            slug="spirit_breaker_planar_pocket",
            desc=[
                "Granted by Aghanim's Scepter.",
                "Barathrum distorts the fabric of space, increasing his own magic resistance by 75%, and redirecting enemy spells targeted at allied heroes within a 900 radius towards him. Does not trigger if the enemy ability is targeted at Spirit Breaker.",
                "Duration: " + hl("7s", "buff") + ".",
            ],
        ),
        new=dict(
            name="Planar Pocket",
            slug="spirit_breaker_planar_pocket",
            desc=[
                "Granted by Aghanim's Scepter. Unit-targeted.",
                "Barathrum gains 75% magic resistance and distorts reality around the selected hero, making any unit-targeted spells cast by enemy heroes on the target to get redirected towards Spirit Breaker. Can be cast on both allied and enemy heroes, but only spells cast by enemies of Spirit Breaker will be redirected. Cast Range: 700."
                + inline_note("Io's Tether is the only exception that will ignore this effect."),
                hl("Redirected spells are not considered as reflected. If Spirit Breaker is under effects such as " + mech_example("Lotus Orb's Echo Shell") + ", redirected spells will be reflected back to the enemy caster", "misc") + ".",
                hl("If the redirected spell has different interactions for allies and enemies, Spirit Breaker will receive the enemy interaction", "rework")
                + ". " + inline_note("Example: Oracle's Fate's Edict will disarm Spirit Breaker even if the ability was redirected from Oracle's ally"),
                "Duration: " + hl("6s", "nerf") + ". " + hl("Dispellable only by Strong Dispel", "nerf") + ".",
            ],
        ),
        summary="Ability reworked.",
        tag="rework",
        rows_first=lambda: [
            # the card shows every change highlighted (old left, new right; cooldown and mana in its headers): rows hidden
            li("Now dispellable only by Strong Dispel", t("NERF"), covered=True),
            li("Cooldown increased from 20s to 25s", b(20, 25, l=True)),
            li("Mana Cost increased from 75 to 100", b(75, 100, l=True)),
            li("Duration decreased from 7s to 6s", b(7, 6), covered=True),
            li("Redirected spells are not considered as reflected. If Spirit Breaker is under effects such as Lotus Orb's Echo Shell, redirected spells will be reflected back to the enemy caster", t("MISC"), covered=True),
            li("If the redirected spell has different interactions for allies and enemies, Spirit Breaker will receive the enemy interaction", t("REWORK"), covered=True),
        ]))

    # Techies
    W(hero_header("Techies"))
    W(ul_open())
    W(li("Base movement speed increased from 300 to 310", b(300, 310)))
    W(ul_close())

    # Templar Assassin
    W(hero_header("Templar Assassin"))
    W(ability("Meld", slug="templar_assassin_meld"))
    W(ul_open())
    W(li("Armor Reduction decreased from 5/6/7/8 to 3.5/5/6.5/8", b([5, 6, 7, 8], [3.5, 5, 6.5, 8])))
    W(li("Bonus Damage decreased from 70/125/180/235 to 55/105/155/205", b([70, 125, 180, 235], [55, 105, 155, 205])))
    W(ul_close())
    W(ability("Psionic Trap", slug="templar_assassin_psionic_trap"))
    W(ul_open())
    W(li("Aghanim's Shard Min Silence Duration decreased from 1s to 0.25s", b(1, 0.25)))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 15 Talent +100 Psi Blades Attack and Split Range replaced with +3 Meld Armor Reduction", t("SWAP")))
    W(li("Level 10 Talent Meld Debuff Duration decreased from +2.5s to +2s", b(2.5, 2)))
    W(ul_close())

    # Terrorblade
    W(hero_header("Terrorblade"))
    W(ul_open())
    W(li("Base Health Regen decreased from 1.5 to 0.5", b(1.5, 0.5)))
    W(ul_close())
    W(ability("Reflection", slug="terrorblade_reflection"))
    W(ul_open())
    W(li("Mana Cost increased from 45/50/55/60 to 60/65/70/75", b([45, 50, 55, 60], [60, 65, 70, 75], l=True)))
    W(ul_close())
    W(ability("Metamorphosis", slug="terrorblade_metamorphosis"))
    W(ul_open())
    W(li("Bonus Damage rescaled from 30/40/50/60 to 20/40/60/80", b([30, 40, 50, 60], [20, 40, 60, 80])))
    W(ul_close())
    W(ability("Demon Zeal", slug="terrorblade_demon_zeal"))
    W(ul_open())
    W(li("Bonus Movement Speed decreased from 100 to 60", b(100, 60)))
    W(ul_close())

    # Timbersaw
    W(hero_header("Timbersaw"))
    W(ability("Exposure Therapy", slug="shredder_exposure_therapy"))
    W(ul_open())
    W(li("Mana gain on tree kill increased from 4/5/6/7 to 4/6/8/10", b([4, 5, 6, 7], [4, 6, 8, 10])))
    W(ul_close())
    W(ability("Flamethrower", slug="shredder_flamethrower"))
    W(ul_open())
    W(li("Building Damage increased from 40% to 50%", b(40, 50)))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 10 Talent Reactive Armor Regeneration per Stack increased from +0.2 to +0.25", b(0.2, 0.25)))
    W(li("Level 20 Talent Exposure Therapy Heals per Tree Destroyed increased from +7 to +10", b(7, 10)))
    W(ul_close())

    # Tinker
    W(hero_header("Tinker"))
    W(ul_open())
    W(li("Base Armor decreased by 2", bstat_h("Tinker", "ArmorPhysical", "7.38c", -2), extra=note_box(hero="Tinker", field="ArmorPhysical", before_patch="7.38c")))
    W(ul_close())
    W(ability("March of the Machines", slug="tinker_march_of_the_machines"))
    W(ul_open())
    W(li("Damage decreased from 17/26/35/44 to 13/22/31/40", b([17, 26, 35, 44], [13, 22, 31, 40])))
    W(ul_close())

    # Tiny
    W(hero_header("Tiny"))
    W(ability("Tree Grab", slug="tiny_tree_grab"))
    W(ul_open())
    W(li("Attack Range decreased from 350 to 300", b(350, 300)))
    W(ul_close())
    W(ability("Grow", slug="tiny_grow"))
    W(ul_open())
    W(li("Attack Speed Reduction increased from 30% to 35%", b(30, 35, l=True)))
    W(ul_close())
    W(ability("Avalanche", slug="tiny_avalanche"))
    W(ul_open())
    W(li("Damage decreased from 100/200/300/400 to 100/190/280/370", b([100, 200, 300, 400], [100, 190, 280, 370])))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 15 Talent Avalanche Damage increased from +70 to +100", b(70, 100)))
    W(ul_close())

    # Treant Protector
    W(hero_header("Treant Protector"))
    W(ability("Nature's Guise", slug="treant_natures_guise"))
    W(ul_open())
    W(li("Damage taken cooldown decreased from 3s to 2.75s", b(3, 2.75, l=True)))
    W(ul_close())
    W(ability("Living Armor", slug="treant_living_armor"))
    W(ul_open())
    W(li("Duration increased from 15/20/25/30s to 18/22/26/30s", b([15, 20, 25, 30], [18, 22, 26, 30])))
    W(ul_close())
    W(ability("Overgrowth", slug="treant_overgrowth"))
    W(ul_open())
    W(li("Cooldown decreased from 120/110/100s to 110/100/90s", b([120, 110, 100], [110, 100, 90], l=True)))
    W(ul_close())

    # Troll Warlord
    W(hero_header("Troll Warlord"))
    W(ability("Berserker's Rage", slug="troll_warlord_berserkers_rage"))
    W(ul_open())
    W(li("Maim Damage increased from 5/10/15/20 to 10/15/20/25", b([5, 10, 15, 20], [10, 15, 20, 25])))
    W(ul_close())

    # Underlord
    W(hero_header("Underlord"))
    W(facet_header("abyssal_underlord_demons_reach"))
    W(ul_open())
    W(li("Atrophy Aura: No longer loses cleave on death", t("BUFF")))
    W(ul_close())
    W(facet_header("abyssal_underlord_summons"))
    W(ul_open())
    W(li("Demonic Warrior damage type changed from Default to Runty", t("REWORK"), extra=inline_note("Runty units deal 25% less attack damage against heroes")))
    W(li("Demonic Archer damage type changed from Default to Piercing", t("REWORK"), extra=inline_note("Piercing units deal 50% more attack damage against non-hero units, but also deal 50% less damage to heroes and heavy units (buildings and siege creeps)")))
    W(ul_close())

    # Undying
    W(hero_header("Undying"))
    W(ul_open())
    W(li("Base Damage increased by 2", bstat_h("Undying", "AttackDamageMin", "7.38c", 2), extra=note_box(hero="Undying", field="AttackDamageMin", before_patch="7.38c") + inline_note("Damage at level 1 increased from 53–61 to 55–63")))
    W(ul_close())
    W(ability("Soul Rip", slug="undying_soul_rip"))
    W(ul_open())
    W(li("Damage/Heal per unit rescaled from 15/25/35/45 to 14/26/38/50", b([15, 25, 35, 45], [14, 26, 38, 50])))
    W(ul_close())

    # Ursa
    W(hero_header("Ursa"))
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 15 Talent Enrage Status Resistance increased from +20% to +25%", b(20, 25)))
    W(ul_close())

    # Vengeful Spirit
    W(hero_header("Vengeful Spirit"))
    W(ul_open())
    W(li("Base Agility increased from 21 to 23", b(21, 23), extra=inline_note("Damage at level 1 increased by 2 (from 47–53 to 49–55)")))
    W(ul_close())
    W(ability("Magic Missile", slug="vengefulspirit_magic_missile"))
    W(ul_open())
    W(li("Stun duration increased from 1.1/1.3/1.5/1.7s to 1.2/1.4/1.6/1.8s", b([1.1, 1.3, 1.5, 1.7], [1.2, 1.4, 1.6, 1.8])))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 20 Talent Wave of Terror Steals Reduced Damage And Armor increased from 20% to 25%", b(20, 25)))
    W(ul_close())

    # Venomancer
    W(hero_header("Venomancer"))
    W(facet_change("venomancer_plague_carrier",
        old_desc=[
            "Plague Ward can be cast on allies, attaching a ward onto them. While attached, wards are untargetable and die one at a time whenever the unit they are attached onto receives 100/150/200/250 damage. Wards attack the same target their attached unit is attacking."
            + inline_note("Wards attached to allies yield 20% of the gold bounty. Has 3 charges. Ward health also increased by 1.5/2/2.5/3% of the carrier's max health."),
        ],
        new_desc=[
            "Septic Shock: Allows Plague Wards to deal Septic Shock damage based on their damage. When Venomous Gale impacts enemy heroes, 2 Plague Wards are created around them based on the current level of Plague Ward.",
        ],
    ))
    W(ability("Septic Shock", slug="venomancer_sepsis", innate=True))
    W(ul_open())
    W(li("Aghanim's Scepter Base Damage per debuff increased from 20% to 25%", b(20, 25)))
    W(li("Aghanim's Scepter no longer gives Plague Wards the ability to deal Septic Shock damage (moved to Plague Carrier facet)", t("DEL")))
    W(ul_close())
    W(ability("Plague Ward", slug="venomancer_plague_ward"))
    W(ul_open())
    W(li("Ward HP increased from 120/230/340/450 to 150/250/350/450", b([120, 230, 340, 450], [150, 250, 350, 450])))
    W(li("Gold Bounty rescaled from 15/17/19/21 to 10/14/18/22", b([15, 17, 19, 21], [10, 14, 18, 22], l=True)))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 20 Talent Gale Creates Plague Wards replaced with +50 Base Damage", t("SWAP")))
    W(ul_close())

    # Viper
    W(hero_header("Viper"))
    W(ability("Poison Attack", slug="viper_poison_attack"))
    W(ul_open())
    W(li("Mana Cost decreased from 24 to 22", b(24, 22, l=True)))
    W(ul_close())
    W(ability("Viper Strike", slug="viper_viper_strike"))
    W(ul_open())
    W(li("Attack Slow increased from 80/120/160 to 100/140/180", b([80, 120, 160], [100, 140, 180])))
    W(ul_close())

    # Visage
    W(hero_header("Visage"))
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 25 Talent Gravekeeper's Cloak Armor increased from 10 to 15", b(10, 15)))
    W(ul_close())

    # Void Spirit
    W(hero_header("Void Spirit"))
    W(ul_open())
    W(li("Base Agility increased from 19 to 21", b(19, 21), extra=inline_note("Damage at level 1 increased by 1 (51–55 to 52–56)")))
    W(ul_close())
    W(ability("Intrinsic Edge", slug="void_spirit_intrinsic_edge"))
    W(ul_open())
    W(li("The tooltip now shows the current values of Health Regen, Armor, Mana Regen, and Magic Resistance gained from the ability", t("QoL")))
    W(ul_close())
    W(ability("Aether Remnant", slug="void_spirit_aether_remnant"))
    W(ul_open())
    W(li("Aghanim's Shard reworked: Creates an additional watcher path that rotates around the remnant, providing True Sight in a 475 radius. The remnants no longer trigger on creeps, instead dealing 50% of their damage every second in both paths", t("REWORK")))
    W(li("Damage increased from 85/135/185/235 to 90/140/190/240", b([85, 135, 185, 235], [90, 140, 190, 240])))
    W(ul_close())
    W(ability("Resonant Pulse", slug="void_spirit_resonant_pulse"))
    W(ul_open())
    W(li("Damage increased from 60/105/150/195 to 60/110/160/210", b([60, 105, 150, 195], [60, 110, 160, 210]), extra=inline_note("Total damage with the talent decreased from 130/175/220/265 at level 15 to 100/150/200/250 at level 10")))
    W(ul_close())
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 10 Talent +50 Aether Remnant Damage replaced with +40 Resonant Pulse Damage", t("SWAP")))
    W(li("Level 15 Talent +70 Resonant Pulse Damage replaced with +60 Aether Remnant Damage", t("SWAP")))
    W(li("Level 15 Talent Aether Remnant Provides 475 Truesight replaced with +20% Resonant Pulse Barrier", t("SWAP"), extra=inline_note("Affects both base and per hero hit values")))
    W(li("Level 10 Talent Mana Regen decreased from +1.75 to +1.5", b(1.75, 1.5)))
    W(li("Level 20 Talent Astral Step Charge Restore Time Reduction decreased from 4s to 3s", b(4, 3)))
    W(ul_close())

    # Warlock
    W(hero_header("Warlock"))
    W(ability("Fatal Bonds", slug="warlock_fatal_bonds"))
    W(ul_open())
    W(li("No longer applies to enemies in Fog of War (once applied, damage still hits enemies in FoW)", t("DEL")))
    W(ul_close())
    W(ability("Shadow Word", slug="warlock_shadow_word"))
    W(ul_open())
    W(li("Effect Radius decreased from 300 to 225", b(300, 225)))
    W(ul_close())

    # Windranger
    W(hero_header("Windranger"))
    W(facet_header("windrunner_tangled"))
    W(ul_open())
    W(li("Shackleshot: Bonus Damage per hero increased from 12/20/28/36 to 40", b([12, 20, 28, 36], 40)))
    W(li("Shackleshot: Damage Buff Duration decreased from 6s to 3/4/5/6s", b(6, [3, 4, 5, 6])))
    W(ul_close())
    W(ability("Powershot", slug="windrunner_powershot"))
    W(ul_open())
    W(li("Cast Range increased from 2600 to 3000", b(2600, 3000), extra=inline_note("Now it matches arrow's range")))
    W(ul_close())
    W(ability("Focus Fire", slug="windrunner_focusfire"))
    W(ul_open())
    W(li("Damage Reduction decreased from 30% to 25%", b(30, 25, l=True)))
    W(ul_close())
    W(ability("Gale Force", slug="windrunner_gale_force"))
    W(ul_open())
    W(li("Cast Range decreased from 1500 to 1200", b(1500, 1200)))
    W(li("Radius decreased from 1000 to 900", b(1000, 900)))
    W(ul_close())

    # Winter Wyvern
    W(hero_header("Winter Wyvern"))
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 10 Talent Damage increased from +30 to +35", b(30, 35)))
    W(li("Level 15 Talent Splinter Blast Shatter Radius decreased from +400 to +300", b(400, 300)))
    W(li("Level 25 Talent Splinter Blast Stun Duration decreased from 1.5s to 1.25s", b(1.5, 1.25)))
    W(ul_close())

    # Witch Doctor
    W(hero_header("Witch Doctor"))
    W(facet_header("witch_doctor_headhunter"))
    W(ul_open())
    W(li("Removed", t("DEL")))
    W(ul_close())
    W(new_facet("witch_doctor_malpractice",
        desc=f"When an enemy dies while under effect of Maledict, 75% of what the next burst damage amount would be is dealt to all enemies in 800 units. This effect works even if the enemy dies to the last burst of damage. {inline_note("Doesn't work on illusion death. Sends projectiles towards enemies within 800 radius. Projectile speed: 1200. Disjointable")}"))
    W(ability("Paralyzing Cask", slug="witch_doctor_paralyzing_cask"))
    W(ul_open())
    W(li("Now deals 20 more damage per bounce by default", t("NEW")))
    W(li("Base Damage increased from 50 to 55/70/85/100", b(50, [55, 70, 85, 100])))
    W(li("Bounces rescaled from 2/4/6/8 to 3/4/5/6", b([2, 4, 6, 8], [3, 4, 5, 6])))
    W(li("No longer deals bonus damage to creeps", t("DEL")))
    W(ul_close())

    # Wraith King
    W(hero_header("Wraith King"))
    W(ul_open())
    W(li("Base movement speed decreased from 315 to 310", b(315, 310)))
    W(li("Base Intelligence decreased from 18 to 16", b(18, 16)))
    W(ul_close())
    W(facet_header("skeleton_king_facet_bone_guard"))
    W(ul_open())
    W(li("Denies on non-skeleton units now count towards skeleton charges", t("NEW")))
    W(ul_close())
    W(ability("Vampiric Spirit", slug="skeleton_king_vampiric_spirit"))
    W(ul_open())
    W(li("Lifesteal decreased from 16/24/32/40% to 10/20/30/40%", b([16, 24, 32, 40], [10, 20, 30, 40])))
    W(li("No longer freezes Reincarnation cooldown while Wraith Delay is active", t("BUFF")))
    W(ul_close())
    W(ability("Reincarnation", slug="skeleton_king_reincarnation"))
    W(ul_open())
    W(li("Can no longer be triggered while under effect of Vampiric Spirit's Wraith Delay (for ceremonial reasons)", t("DEL")))
    W(ul_close())

    # Zeus
    W(hero_header("Zeus"))
    W(subgroup("Talents"))
    W(ul_open())
    W(li("Level 10 Talent +1.75 Mana Regen replaced with +1 Heavenly Jump Target", t("SWAP")))
    W(li("Level 15 Talent +1 Heavenly Jump Target replaced with -0.4s Arc Lightning Cooldown", t("SWAP")))
    W(li("Level 25 Talent Static Field Damage increased from +1% to +1.5%", b(1, 1.5)))
    W(ul_close())

    write_footer()
    save_html('patches/7.39.html')
