"""known_exceptions.py — shared allowlists for ability/icon audits.

Imported by both audit_abilities.py and check_icons.py so the two scripts
cannot drift. No network/IO side effects at import time — this module is
data-only and safe to import from any audit context.

Maintenance rules (read before adding entries):

- KNOWN_HISTORICAL_RENAMES: 3-tuple (hero, display, content_file). Scope
  to the specific p<version>.py where the historical name is correct.
  Never suppress globally — the same (hero, display) in a current patch
  file is a real bug.

- KNOWN_NON_DATAFEED_ABILITIES: each entry MUST be confirmed against
  data/abilities_slim.json (extracted from npc_dota_hero_<slug>.txt KV
  files, the authoritative source per sloppy_kv_files_authoritative
  memory). A local PNG existing is NOT sufficient evidence — that was
  the circular-validation bug fixed in commit 717694c4.

- KNOWN_DISPLAY_NAME_OVERRIDES: 3-tuple (hero, display_used,
  resolved_slug). For content describing a facet-applied effect on top
  of a base ability, where display intentionally differs from Valve's
  base name_loc.

- KNOWN_ICON_URL_PSEUDO_SLUGS: synthetic pseudo-slugs paired with an
  explicit icon_url= override at the call site. The call supplies its
  own icon and bypasses CDN lookup entirely.

- KNOWN_SYNTHETIC_SUBBLOCKS: visual sub-blocks of a real parent
  ability that do NOT exist as standalone engine slugs. Used as layout
  conventions to render per-element/per-stance bonuses under their own
  heading. Each entry must document the parent engine ability it
  visually decomposes.

- KNOWN_INNATE_NO_CDN_ICON: innates whose engine entry exists
  (abilities_slim.json with is_innate=True) but Valve publishes no
  public CDN icon. Rendered via the elements.py innate-icon fallback
  (data-slug attr + INNATE_ICON_URL), NOT a duplicated PNG file.
  Builders that reference these slugs should emit innate_icon.png
  directly rather than a 404-then-onerror dance.
  An entry goes here only after the game files were searched too (owner
  2026-10-26: "если не находишь — ищешь в файлах игры"):
  scripts/fetch/fetch_icons.py tries the KV AbilityTextureName and the
  client's pak01_dir.vpk by itself (7.41 Squee's Scope = Stasis Trap's icon).
"""

KNOWN_HISTORICAL_RENAMES = {
    ("Lich", "Death Charge", "p739b.py"),  # renamed to Sacrifice in 7.41
    ("Dark Seer", "Aggrandize", "p738b.py"),  # innate; Valve renamed to Quick Wit after 7.38b
    ("Dark Seer", "Aggrandize", "p738.py"),   # same innate, 7.38 (predates the Quick Wit rename)
    ("Lich", "Death Charge", "p737c.py"),     # the 7.37 innate; renamed to Sacrifice in 7.41
    ("Silencer", "Brain Drain", "p737.py"),   # the 7.37 innate; renamed to Suffer In Silence later
}

KNOWN_NON_DATAFEED_ABILITIES = {
    # 7.38 innates that were renamed/removed later, so not in the current datafeed
    ("Beastmaster", "beastmaster_call_of_the_wild_hawk"),
    # 7.38 abilities that live herodata no longer lists under these display names
    ("Bloodseeker", "bloodseeker_blood_mist"),
    ("Dazzle", "dazzle_bad_juju"),
    ("Muerta", "muerta_parting_shot"),
    ("Faceless Void", "faceless_void_time_zone"),
    ("Crystal Maiden", "crystal_maiden_blueheart_floe"),
    ("Drow Ranger", "drow_ranger_vantage_point"),
    ("Io", "wisp_essence_conduction"),
    ("Nyx Assassin", "nyx_assassin_nyxth_sense"),
    ("Snapfire", "snapfire_buckshot"),
    ("Venomancer", "venomancer_sepsis"),
    ("Morphling", "morphling_accumulation"),
    ("Skywrath Mage", "skywrath_mage_ruin_and_restoration"),
    ("Beastmaster", "beastmaster_rugged"),
    ("Clinkz", "clinkz_bone_and_arrow"),
    ("Centaur Warrunner", "centaur_rawhide"),
    ("Night Stalker", "night_stalker_heart_of_darkness"),
    ("Morphling", "morphling_morph_replicate"),
    ("Lina", "lina_combustion"),
    ("Monkey King", "monkey_king_primal_spring"),
    ("Spectre", "spectre_reality"),
    ("Tinker", "tinker_keen_teleport"),
    ("Anti-Mage", "antimage_counterspell_ally"),
    ("Brewmaster", "brewmaster_primal_companion"),
    ("Clinkz", "clinkz_tar_bomb"),
    ("Lone Druid", "lone_druid_spirit_bear_return"),
    ("Lone Druid", "lone_druid_spirit_bear_entangle"),
    ("Oracle", "oracle_diviners_deck"),
    ("Chen", "chen_summon_convert"),        # renamed to Zealot in a later patch; historical in p738c.py
    ("Medusa", "medusa_venomed_volley"),    # old facet-specific ability, not in live herodata
    ("Brewmaster", "brewmaster_belligerent"),  # innate (7.38b-era KV), not in current abilities_slim.json
    ("Ringmaster", "ringmaster_crystal_ball"),   # Sideshow Secrets sub-ability, not surfaced in live API
    ("Ringmaster", "ringmaster_weighted_pie"),   # Sideshow Secrets sub-ability, not surfaced in live API
    ("Tinker", "tinker_defense_matrix"),    # not surfaced in live herodata API
    # Dropped from Valve's live herodata on 2026-11-19 (datafeed update); all six are
    # in abilities_slim.json, so the older patch pages that name them stay correct.
    ("Beastmaster", "beastmaster_drums_of_slom"),
    ("Lycan", "lycan_apex_predator"),
    ("Juggernaut", "juggernaut_swift_slash"),
    ("Meepo", "meepo_megameepo"),
    ("Chaos Knight", "chaos_knight_fundamental_forging"),
    ("Nyx Assassin", "nyx_assassin_neuro_sting"),
    # Familiar's self-cast Stone Form (7.41e). Exists in abilities_slim.json as
    # "Stone Form"; live herodata only lists the Familiars' own entry.
    ("Visage", "visage_stone_form_self_cast"),
    # Centaur's Aghanim's Scepter ability (7.41f row). In abilities_slim.json as "Hitch A Ride"
    # (KV centaur_mount); Valve's live herodata does not list it (audit-live 2026-09-17).
    ("Centaur Warrunner", "centaur_mount"),
    # 7.38 innates shown as the old side of later replacements (content/p738.py, commit 28a6ea6c); all in
    # abilities_slim.json with is_innate=True, gone from live herodata (audit-live 2026-09-27)
    ("Meepo", "meepo_sticky_fingers"),
    ("Mirana", "mirana_selemenes_faithful"),
    ("Winter Wyvern", "winter_wyvern_eldwurm_scholar"),
    ("Keeper of the Light", "keeper_of_the_light_special_reserve"),
    ("Lone Druid", "lone_druid_gift_bearer"),
    # Slark's 7.39-era innate (data/stats/7.39/heroes/npc_dota_hero_slark.txt "slark_barracuda", Innate 1); p739b
    # showed it under slark_pounce, i.e. Pounce's icon and link (audit 2026-10-03)
    ("Slark", "slark_barracuda"),
    # 7.37-era innates in content/p737e.py (data/stats/7.37e/heroes KV, abilities_slim is_innate=True), gone from
    # live herodata (2026-10-28)
    ("Outworld Destroyer", "obsidian_destroyer_ominous_discernment"),
    ("Sven", "sven_vanquisher"),
    ("Invoker", "invoker_mastermind"),      # removed in 7.38, its own block there since 2026-10-29
    # 7.37-era innates of content/p737d.py (data/stats/7.37d/heroes KV "Innate" "1"), gone from live herodata (2026-10-29)
    ("Juggernaut", "juggernaut_duelist"),
    ("Tidehunter", "tidehunter_blubber"),
    # 7.37b innates of content/p737b.py (KV "Innate" "1" that build), gone from live herodata (2026-10-30)
    ("Ancient Apparition", "ancient_apparition_death_rime"),
    ("Visage", "visage_lurker"),
    # 7.36 innates removed in 7.37 (content/p737.py "Ability removed"; KV of 7.36c), gone from live herodata (2026-10-30)
    ("Luna", "luna_selemenes_favor"),
    # 7.37 innates of content/p737.py (KV of 7.37, data/stats/7.37/heroes), gone from live herodata (2026-10-30)
    ("Dark Seer", "dark_seer_mental_fortitude"),
    ("Enigma", "enigma_gravity_well"),
    ("Rubick", "rubick_might_and_magus"),
    ("Earthshaker", "earthshaker_spirit_cairn"),
    ("Elder Titan", "elder_titan_tip_the_scales"),
    ("Templar Assassin", "templar_assassin_third_eye"),
    ("Weaver", "weaver_rewoven"),
}

KNOWN_DISPLAY_NAME_OVERRIDES = set()

KNOWN_ICON_URL_PSEUDO_SLUGS = {
    "brewmaster_earth_unit", "brewmaster_storm_unit",
    "brewmaster_fire_unit", "brewmaster_void_unit",
    # a summon's unit block (7.42 Ancient Thunderhide): the dashed line from its ability finds it by this slug
    "beastmaster_thunderhide_unit",
}

KNOWN_SYNTHETIC_SUBBLOCKS = {
    # Brewmaster Drunken Brawler per-element stance bonus blocks
    # (parent: brewmaster_drunken_brawler).
    "brewmaster_drunken_brawler_earth",
    "brewmaster_drunken_brawler_storm",       # 7.37–7.39 had four stances
    "brewmaster_drunken_brawler_fire",
    "brewmaster_drunken_brawler_void",
}

KNOWN_INNATE_NO_CDN_ICON = {
    "queenofpain_succubus",       # Succubus innate
    "terrorblade_dark_unity",     # Dark Unity innate
    "wisp_essence_conduction",    # Io innate — no CDN art
    "ursa_maul",                  # Maul innate — Valve CDN 404 (checked 7.41f)
    "dark_seer_aggrandize",         # not in the client VPK nor the CDN (2026-09-26); the old PNG was unofficial
    "dawnbreaker_break_of_dawn",    # not in the client VPK nor the CDN (2026-09-26); the old PNG was unofficial
    "earthshaker_slugger",          # not in the client VPK nor the CDN (2026-09-26); the old PNG was unofficial
    "ember_spirit_immolation",      # not in the client VPK nor the CDN (2026-09-26); the old PNG was unofficial
    "enigma_event_horizon",         # not in the client VPK nor the CDN (2026-09-26); the old PNG was unofficial
    "faceless_void_distortion_field", # not in the client VPK nor the CDN (2026-09-26); the old PNG was unofficial
    "hoodwink_mistwoods_wayfarer",  # not in the client VPK nor the CDN (2026-09-26); the old PNG was unofficial
    "mars_dauntless",               # not in the client VPK nor the CDN (2026-09-26); the old PNG was unofficial
    "naga_siren_eelskin",           # not in the client VPK nor the CDN (2026-09-26); the old PNG was unofficial
    "primal_beast_colossal",        # not in the client VPK nor the CDN (2026-09-26); the old PNG was unofficial
    "silencer_brain_drain",         # not in the client VPK nor the CDN (2026-09-26); the old PNG was unofficial
    "storm_spirit_galvanized",      # not in the client VPK nor the CDN (2026-09-26); the old PNG was unofficial
    "void_spirit_intrinsic_edge",   # not in the client VPK nor the CDN (2026-09-26); the old PNG was unofficial
    "dark_seer_mental_fortitude",   # old innate on an old -> new card; no art in the VPK nor the CDN (2026-09-26)
    "keeper_of_the_light_mana_magnifier", # old innate on an old -> new card; no art in the VPK nor the CDN (2026-09-26)
    "keeper_of_the_light_special_reserve", # old innate on an old -> new card; no art in the VPK nor the CDN (2026-09-26)
    "lone_druid_gift_bearer",       # old innate on an old -> new card; no art in the VPK nor the CDN (2026-09-26)
    "slark_barracuda",              # old innate on an old -> new card; no art in the VPK nor the CDN (2026-09-26)
    "spectre_spectral",             # old innate on an old -> new card; no art in the VPK nor the CDN (2026-09-26)
    "wisp_sight_seer",              # Io's old innate on the 7.39 old -> new card (was mislabelled wisp_essence_conduction);
                                    # Valve CDN 404 (2026-10-03)
    # named in the "whole old upgrade" Aghanim cards (2026-10-25); no AbilityTextureName, not in the client VPK nor
    # the CDN (scripts/fetch/fetch_icons.py, 2026-10-26)
    "clinkz_bone_and_arrow",
    "slardar_seaborn_sentinel",
    # 7.37-era innates of content/p737e.py: not in the client VPK nor the CDN (scripts/fetch/fetch_icons.py, 2026-10-28)
    "obsidian_destroyer_ominous_discernment",
    "sven_vanquisher",
    "invoker_mastermind",           # 7.37 innate removed in 7.38; not in the client VPK nor the CDN (2026-10-29)
    "juggernaut_duelist",           # 7.37d innates: not in the client VPK nor the CDN (scripts/fetch/fetch_icons.py,
    "tidehunter_blubber",           # 2026-10-29)
    "ancient_apparition_death_rime",  # 7.37b innates: not in the client VPK nor the CDN (fetch_icons.py, 2026-10-30)
    "visage_lurker",
}

# Hero abilities no Ability slot or facet ever names (7.08 → today) that were in the game all the same: the game
# grants them in code. Each with the evidence; tools/build_ability_registry.py marks them kind "code" and the site
# keeps them. Every other never-slotted one is dust in the files (data/rules/abilities_not_in_game.json).
KNOWN_UNSLOTTED_REAL = {
    "dragon_knight_frost_breath": "Elder Dragon Form level 3 (Liquipedia: Dragon Knight, desc4 Frost Breath)",
    "lone_druid_entangling_claws": "the Spirit Bear's ability (owner 2026-10-27)",
    "meepo_fling": "Meepo's Aghanim's Scepter ability (owner 2026-10-27)",
    "lycan_summon_wolves_hightail": "the wolves' ability (Liquipedia: Lycan, Lycan Wolf Hightail)",
    "morphling_hybrid": "Aghanim's Scepter 7.08 (data/rules/aghs_granted_old.json; Liquipedia {{A|Morphling|Hybrid}})",
    "tinker_shrink_ray": "Aghanim's Scepter 7.28 (Liquipedia: Version 7.28, Scepter Rework: Shrink Ray)",
    "treant_super_bloom": "Aghanim's Scepter 7.40 (Liquipedia: Treant Protector, Super Bloom buff)",
    "undying_tombstone_unit_grab": "Tombstone's Grab Ally 7.33–7.33d (Liquipedia: {{A|Undying|Grab Ally (7.33-7.33d)}})",
    # 7.42 (2026-11-28): granted in code / shown inside another ability's tooltip, not in a hero slot
    "chen_anoint": "Anoint Zealot: every creep Chen dominates gets it (7.42 patch notes, Chen rework)",
    "brewmaster_primal_split_earth_brewling": "Primal Split's tooltip sub-ability: the Earth Brewling's stats (7.42)",
    "brewmaster_primal_split_storm_brewling": "Primal Split's tooltip sub-ability: the Storm Brewling's stats (7.42)",
    "brewmaster_primal_split_fire_brewling": "Primal Split's tooltip sub-ability: the Fire Brewling's stats (7.42)",
}
