# Weights — how a patch row becomes a number

> Research notes. The scripts named here (`scrape_static.py`, `t_events.py`, `weights_from_ladder.py`, `consensus.py`, …) were one-off and are not kept in the repository.

Living doc. Review with findings: [weights-review.md](weights-review.md). Decisions by the owner (2026-09-16):
**two scales** (net balance `w` + volume `v`), **hybrid magnitude** (Valve's typical step for base
stats, typical % per type otherwise).

## Formula (patch/weights.py)

```
row net    = weight(type) × context × direction × magnitude
row volume = weight(type) × context × magnitude          (reworks: magnitude 1, no sign)
w, v       = Σ rows of the entity in that patch  →  _dynamics.json patches[ver]["w"|"v"]
```

| Piece | Source | Notes |
|---|---|---|
| type | ordered regex table `CAT`, matched on the text **before the first verb** (increased/decreased/…); `replaced with …` rows use the new effect | bkb_pierce/chance demoted to the end; projectile before move_speed; `damage block` → armor |
| weight | `data/rules/valve_weights.json` → `final` | consensus rank shrunk to `other` (0.40) when < 3 signals: `respawn 0.97→0.59`, `chance 0.93→0.58`, `bkb_pierce 0.90→0.57`; `cost 0.45`, `turn_rate 0.2`, `other 0.4` are manual |
| context | `valve_weights.json` → `context` | ultimate 1.3 (slugs read from the latest KV `AbilityType ULTIMATE`, 151), ability/innate/scepter/base stat/item 1.0, shard 0.9, facet 0.8, talent 10/15/20/25 = 0.5/0.6/0.7/0.8 (lowered with signal J) |
| direction | tags | buff +1, nerf −1, sole `new`/`del` ±1.0 for heroes/units (unpriced item rows ±2, ×2 more without a number, since 2026-11-11; whole ability/facet ±`WHOLE_W`; item leaving the game 0 — see "DEL and NEW rows"), rework/misc/qol 0 |
| magnitude | hybrid | GENERAL rows: `|Δ| / typical_step` (MS 5, base dmg 3, stats 2, stat gain 0.2, armor 1, HP regen 0.5, mana regen 0.25 …). Other rows: `mean|%| / typical_pct[type]` (signal C medians: cooldown 17.7, damage 17.8, health 25, cast_point 42.9 …); 0% badges count; "Recipe … Total cost …" uses the total. Cap 3. No badge → 1.0 |

## Signal J — Valve's exchange rate (done 2026-09-16)

From the 3 865 buff↔nerf compensation pairs inside one (hero, patch) (`cde_dynamics.json`): if Valve gives
+b % of X and takes −n % of Y in the same breath, then `value(X)·b ≈ value(Y)·n`. Least squares on
`log u_X − log u_Y = log n − log b` (anchor: mean log u = 0), 200-sample bootstrap for the CI. `u` = value of
+1 % of the type. Stored in `valve_weights.json → J`.

First fit (2026-09-16; superseded 2026-09-25, see below): base_damage 2.80, move_speed 2.11,
attack_speed 1.47, mana_cost 1.42, crit 1.31, range 1.25, stats 1.21, cooldown 1.19, damage 1.06 … cast_point 0.46.

**Refit 2026-09-25 (`tools/fit_signal_j.py`):** the first fit pooled hero **base-stat** events with
ability/talent events. Base stats move in tiny % steps (+5 of 300 MS = 1.7 %, +3 of 55 damage = 5 %), so they
pushed `u` up for the types that also name spell parameters — but the site never applies J to base-stat rows
(those use the typical step). A spell's "Base Damage 270 → 240" was therefore valued 2.6× the same change
named "Damage". The refit types base-stat events separately (`base:<type>`, stored as `J.base_u` for
reference: base damage 3.81, base MS 5.30, base stats 1.36) — 3 728 pairs, types with ≥ 30 sides:

| type | u | 95 % CI | | type | u | 95 % CI |
|---|---|---|---|---|---|---|
| crit | 1.66 | 1.12–2.23 | | silence | 1.02 | 0.69–1.56 |
| mana_cost | 1.35 | 1.21–1.52 | | damage | 1.02 | 0.94–1.11 |
| attack_speed | 1.29 | 1.03–1.57 | | stun | 0.97 | 0.81–1.17 |
| base_damage | 1.23 | 1.01–1.53 | | projectile | 0.87 | 0.69–1.06 |
| range | 1.23 | 1.09–1.36 | | health | 0.87 | 0.75–0.98 |
| cooldown | 1.17 | 1.06–1.28 | | armor | 0.85 | 0.68–1.06 |
| move_speed | 1.12 | 0.96–1.32 | | slow | 0.78 | 0.66–0.94 |
| duration | 1.12 | 1.00–1.25 | | charges | 0.75 | 0.63–0.91 |
| cast_range | 1.09 | 0.91–1.27 | | stats | 0.72 | 0.59–0.93 |
| mana | 0.73 | 0.45–1.15 | | gold_xp | 0.69 | 0.46–1.01 |
| lifesteal | 0.67 | 0.50–0.99 | | magic_res | 0.53 | 0.35–0.80 |
| cast_point | 0.39 | 0.33–0.45 | | vision | — | < 30 sides, consensus weight |

**How it is used:** for every row with % badges the value is now `u[type] × mean|%| / 20` (a 20 % change of
a u = 1 type = 1.0) — this replaces `weight × magnitude` for those rows, because J measures exactly "how much
of X Valve trades for how much of Y". Base-stat rows (typical step), rows without numbers and types without
J keep the consensus weight. Talent multipliers lowered to 0.5/0.6/0.7/0.8 (talent bonuses are small
numbers, so their % swings are huge). Classifier: last-matching category in the trimmed parameter name
("Movement speed bonus **duration**" → duration), ties to the earlier category ("Bolt Speed" → projectile).

Re-checked after the change: revert backtest Q1→Q5 = 4.6 % → 11.2 %; `corr(w, buff−nerf)` 0.85 → 0.83.

## Items — gold scale (review E.6, done 2026-09-16; every stat since 2026-09-25)

Item rows that move **gold** are scored in gold: `fraction = gold / item cost`, where the gold comes from the
price list below (signal A v2, per patch version, `data/rules/item_stat_prices.json`, %-stats per 1 %) and the
cost is the mean of the item's cost before and after the patch (`data/stats/<ver>/items.json` of the version and
of the previous one; Heaven's Halberd 7.38: 3500 → 2600 = 3050). `net = 0.6 × sign × 5 × fraction` (20 % of
the item's value = 1.0; 0.6 = median hero type weight), **linear** — so the rows of one item add up to
Δ(stat value − cost) — with a safety cap at the whole item (5 × fraction ≤ 5, net ≤ 3.0; no row reaches it).
Until 2026-09-25 the cap was 3 (60 % of the item) and only a few stats were priced.
A row is priced only when its parameter name IS the item's stat line ("Agility bonus", "Bonus Damage", "Mana
Regen"); "Glimmer Bonus Movement Speed", "Dominated Creep movement speed", "Arctic Blast damage", "Corrosion
armor reduction" go through the hero formula. Cost rows: "Total cost unchanged" (in the row or its inline
note) = 0; a basic item's "Cost A → B" and a lone "Recipe cost A → B" are gold deltas like "Total cost A → B".
Items the shop does not sell (Roshan drops, neutral items: `not_for_sale`) have no price.
Examples 7.41f: Infused Raindrops −0.2 mana regen = 47 g of a 225 g item → −0.62; Octarine +200 g of 5000 →
−0.12; Satanic lifesteal 30 → 25 % = 250 g of 5050 → −0.15.

## Item prices — every stat in gold (2026-09-25)

Owner's request: find the gold price of every stat items have, value everything with it, count the item's
cost, decide how to count mana costs, and count a stat that is replaced by a passive (Heaven's Halberd 7.38 lost
+25 % Evasion and got Passive: Damage Block).

**A new patch only adds its own prices** (2026-12-27; a step of `tools/new_patch.py`): priced patches keep theirs, and each
patch is read with its own tooltips. Read with a later patch's tooltips old items lose stats: 7.42's texts took the
attack speed % out of every patch since 7.35 and moved their weights. `--all` prices everything anew: compare the weights.

**Method** (`tools/fit_item_prices.py`, needs numpy + scipy; reads `data/stats/<v>/items.txt`, else the patch's own
build from the game-files store (`patch/game_files.py`); 118 versions 7.08 → 7.41f, ~11 s):
1. *Which KV values are stats* — Valve's own tooltips: `DOTA_Tooltip_ability_<item>_<field>` = "+$armor",
   "%+Slow Resistance" is a line of the item's stat list, the label names the stat. Items no longer in the
   tooltips use the field-name map learned from the same tooltips. Melee/ranged variants (Phase Boots damage,
   Power Treads speed) count at their mean.
2. *Pure items* — purchasable, no active, no ability heading in the tooltip (Aghanim's Scepter's "Ability
   Upgrade"), every non-zero value is a stat line: all basic items, Sange / Yasha / Kaya and their pairs,
   Aether Lens, Octarine Core, Dragon Lance, Butterfly, Vanguard … (67 items in 7.41f, 64 in 7.38). An item
   with an active or another passive carries value we cannot see, so it is not used.
3. *Damage block is a stat*: chance × (melee block + ranged block) / 2 = expected damage blocked per attack
   (Vanguard 60 % × (50 + 25) / 2 = 22.5; Halberd 7.38 60 % × (60 + 30) / 2 = 27).
4. `cost = Σ price × amount` over the pure items: non-negative least squares, squared misses weighted 1/cost.
   Upgrades price what only exists on upgrades: Sange's recipe pays for slow resistance + health restoration.
5. *Weak prior*: a stat that a single-stat basic item sells gets a quarter-weight virtual item at that item's
   rate (Ogre Axe 100 g per Strength …); %-stats without one get the median rate of the anchored %-stats. It
   only decides what the data cannot — the Sange / Kaya families always bring their %-stats together, so only
   the family total is identified and the split is the prior's.
6. Confidence: **anchor** (a single-stat basic item sells it), **fit** (≥ 2 pure items identify it),
   **single** (one pure item), **prior** (only the family total is identified). Unidentified or zero → no
   price → the row keeps the old per-type weight.

| stat | unit | 7.38 | 7.41f | confidence (7.41f) | priced by |
|---|---|---|---|---|---|
| strength | per point | 75.1 | 75.0 | anchor | Gauntlets / Belt / Ogre Axe / Reaver |
| agility | per point | 67.2 | 66.9 | anchor | Slippers / Band / Blade / Eaglesong |
| intelligence | per point | 70.9 | 72.4 | anchor | Mantle / Robe / Staff / Mystic Staff |
| all_stats | per point | 151.3 | 151.3 | anchor | Circlet / Crown / Diadem / Ultimate Orb |
| damage | per point | 56.7 | 56.5 | anchor | Blades / Broadsword / Claymore / Mithril / Demon Edge / Relic |
| armor | per point | 116.8 | 118.8 | anchor | Ring of Protection / Chainmail / Splintmail / Platemail |
| attack_speed | per point | 26.5 | 25.9 | anchor | Gloves / Blitz Knuckles / Hyperstone |
| attack_speed_pct (base) | per 1 % | 25.7 | 18.0 | single | Butterfly |
| move_speed | per point | 15.0 | 15.0 | anchor | Wind Lace |
| move_speed_pct | per 1 % | 31.1 | 32.6 | fit | Yasha, Sange and Yasha, Yasha and Kaya |
| boots_move_speed | per point | 11.1 | 11.1 | anchor | Boots of Speed (does not stack, sold cheaper) |
| health | per point | 2.38 | 2.62 | anchor | Fluffy Hat / Vitality Booster |
| mana | per point | 3.62 | 3.21 | anchor | Wizard Hat / Energy Booster |
| health_regen | per point | 135.8 | 141.1 | anchor | Ring of Regen / Ring of Health / Ring of Tarrasque |
| mana_regen | per point | 217.4 | 234.3 | anchor | Sage's Mask / Void Stone / Tiara |
| magic_res | per 1 % | 40.0 | 48.0 | anchor | Shawl / Cloak |
| evasion | per 1 % | 53.9 | 64.2 | anchor | Talisman of Evasion |
| lifesteal | per 1 % | 50.0 | 50.0 | anchor | Morbid Mask |
| spell_lifesteal | per 1 % | 58.3 | 43.3 | anchor | Voodoo Mask |
| spell_amp | per 1 % | 9.35 | 24.8 | prior | Kaya family |
| slow_res | per 1 % | 17.6 | 19.9 | prior | Sange family |
| status_res | per 1 % | 30.3 | 31.0 | prior | Sange and Yasha |
| restoration_amp (health restoration, "health and lifesteal amp") | per 1 % | 17.6 | 19.5 | prior | Sange family |
| mana_regen_amp | per 1 % | 11.4 | 20.3 | prior | Kaya family |
| manacost_reduction | per 1 % | 25.4 | 25.3 | prior | Kaya and Sange |
| cast_speed | per 1 % | 27.7 | 25.9 | prior | Yasha and Kaya |
| cooldown_reduction | per 1 % | 35.9 | 45.8 | single | Octarine Core |
| cast_range | per point | 2.86 | 3.23 | single | Aether Lens |
| attack_range | per point | 0.94 | 1.90 | single | Dragon Lance |
| aoe_bonus | per point | — | 22.5 | anchor | Chasm Stone (from 7.41) |
| damage_block | per expected blocked damage | 21.9 | 18.2 | single | Vanguard |

Upgrades are more gold-efficient than basic items (Ogre Axe sells Strength at 100 g, the fit says 75 g), so
stats that only exist on upgrades look cheap — most of all **attack range**: Dragon Lance's recipe barely pays
for its extra Strength / Agility, so 10 range ≈ 19 g (Dragon Lance −10 range 7.41: −0.43 → −0.02). No
stable price: `primary_attribute` (Power Treads has an active), `max_mana_pct` (only Null Talisman).

**Applied to item rows** (`patch/weights.py → _item_gold`):
- a priced stat changed ("Strength bonus 26 → 30"), added or removed — property-pane sides ("+20 Strength"
  DEL), "Provides +8 Agility", "No longer provides +12 Health Regen, +6 Mana Regen, or +20 Damage", an aura's
  "now also provides +2.5 Health Regen" (the wearer's share, a lower bound) — `amount × price`;
- "Now provides +8 Mana Regen instead of +50 Damage" (REWORK) — both sides, signed by the gold (Khanda 7.38
  −0.59); a rework row that names only the new side stays sign-less;
- a **Damage Block** passive gained / lost — its chance × block × the damage-block price; numbers from the row,
  else from the KV (`damage_block` in the price file; the previous patch for a removed block). So Halberd 7.38
  counts both sides: −25 % Evasion (−1.32) and +Damage Block (+0.58);
- the **components panel** (`components_change` / `auto_components_change`): the total A → B is scored as a
  "Total cost" row when the item block ends, unless an li() row of the block states the cost itself ("Total
  cost A → B", "Total cost unchanged", "Cost A → B") — that row wins, nothing is counted twice. Not tallied as
  a tag. 7 panels score in the 20 annotated patches (the other 36 have a cost row, an unchanged total or are
  new items);
- an active's **mana cost** — see below.
Everything else (actives, cooldowns, conditional bonuses) keeps the hero formula / NEW-DEL card weight.

**Mana costs — rule**: `gold = |Δmana| × gold per max mana` (last level that changed; "now has a 50 mana
cost" = 50), on the item gold scale. The mana a cheaper active saves is mana you need in the pool when you
press the button — the same thing Valve sells as max mana (3.2 g per point in 7.41f). Items without a price
(neutral items) are measured against `ref_cost`, the median cost of purchasable items with an active (3788 g).
Why not the % (signal J, 1.35 per 1 %): J is Valve's rate for hero spells; applied to "Disarm 75 → 25"
(−67 %) it gave +2.51, the heaviest row of the Halberd rework — worth 1.5 × the item's whole price cut. Data:
- Valve's own price of cheaper spells: Kaya and Sange's 25 % mana cost reduction = 25 × 25.3 = 630 g. A hero
  spends ~500 mana per rotation (median max-level spell 100 mana × 4 spells + an item active, median 100):
  25 % of it ≈ 125 mana ≈ 400 g at the max-mana price — same order as Valve's 630 g. The %-rule valued 25 %
  off ONE item active at ≈ 1.5 (≈ 45 % of a 3000 g item ≈ 1400 g), more than Valve charges for 25 % off
  everything;
- the 18 item mana-cost rows of the annotated patches: median |score| 1.98 → 0.14 (other item rows 0.48); 11
  of the 46 largest item rows were mana costs, now none. Hero spells keep J.

**Heaven's Halberd 7.38** (`w` +0.70 → **−1.43**, volume 8.31 → 9.10):

| row | before | after |
|---|---|---|
| DEL +20 Strength | −0.24 | −1.48 |
| DEL +25 % Evasion | −0.30 | −1.32 |
| DEL +25 % Slow Resistance | −0.27 | −0.43 |
| DEL +25 % Health and Lifesteal Amp | −0.36 | −0.43 |
| NEW +275 Health | +0.21 | +0.64 |
| NEW +6 Health Regen | +0.21 | +0.80 |
| NEW +5 All Attributes | +0.24 | +0.74 |
| NEW Passive: Damage Block (60 % × 60 / 30) | +0.29 | +0.58 |
| components panel: total cost 3500 → 2600 | — | +0.89 |
| Disarm can now be dispelled (NERF) | −0.48 | −0.48 |
| Disarm mana cost 75 → 25 | +2.51 | +0.18 |
| Disarm duration on ranged 5 s → 4 s | −1.11 | −1.11 |

The stat swap plus the price cut nets ≈ 0 (stats −912 g, price −900 g: Valve priced the rework fairly); the
item is a nerf because of the Disarm changes.

**Largest moves** (item cells, net `w`, 20 annotated patches; 147 of 583 item cells change, no hero cell):

| patch | item | before | after | why |
|---|---|---|---|---|
| 7.38c | Pollywog Charm | +2.79 | +0.12 | mana cost 40 → 0 (neutral, vs ref cost) |
| 7.39 | Rod of Atos | −3.17 | −0.53 | mana cost 50 → 100 |
| 7.39d | Outworld Staff | −2.43 | −0.07 | mana cost 40 → 65 |
| 7.41d | Witchbane | +4.29 | +2.04 | mana cost 150 → 50 |
| 7.39 | Gleipnir | −2.41 | −0.26 | mana cost 100 → 150 |
| 7.38 | Heaven's Halberd | +0.70 | −1.43 | see above |
| 7.41e | Veil of Discord | +2.22 | +0.14 | mana cost 50 → 25 |
| 7.38 | Gleipnir | +2.65 | +0.81 | chains mana cost +200 → +100 in gold; +200 Mana priced |
| 7.38b | Glimmer Cape | −4.00 | −2.21 | mana cost 90 → 125 |
| 7.38c | Crippling Crossbow | +1.80 | +0.07 | mana cost 75 → 50 |
| 7.39d | Pavise | +2.00 | +0.32 | mana cost 100 → 60 |
| 7.38 | Abyssal Blade | +1.01 | −0.27 | pane in gold: +16 Str vs −250 HP, −10 regen, −block |
| 7.40 | Ethereal Blade | +0.03 | −1.16 | lost +300 Mana, +3 regen, +250 cast range (priced) |
| 7.38 | Revenant's Brooch | +0.09 | +1.26 | components panel 4900 → 3300 (old stats not listed) |
| 7.41 | Refresher Orb | +2.08 | +0.98 | mana cost 400 → 325 |

**Blind-judge agreement** (Spearman ρ of |score| vs grade, `outputs/agreement*.json`): sample 1 **0.402 →
0.406**, sample 2 (mean of two judges) **0.461 → 0.417**; item rows only: 0.64 → 0.72 (n = 15), 0.51 → 0.27
(n = 21). The sample-2 loss is three item rows the judges grade 2–2.5 that moved from the J scale to the much
quieter gold scale (Pollywog mana 40 → 0: 2.79 → 0.12; Yasha and Kaya mana regen amp −10 %: 1.08 → 0.14;
Abyssal health restoration −4 %: 0.87 → 0.04). Scale, not price: Valve's typical item stat change is 6.4 % of
the item's cost (median of 748 KV changes 7.08 → 7.41f; cost changes 4.0 %), which the 20 % = 1.0 scale turns
into 0.19 while a typical hero change is ~1.0. Calibrating the scale to it (typical change = 1.0, K = 15.6)
gives 0.397 / 0.437 — no clear gain, not applied (open question).

### Neutral enchantments in gold (2026-11-26)

Owner: the stats of an enchantment have shop prices, so its rows count in gold like an item's
(`patch/enchant_gold.py`, called from `_row_scores` for `kind == "enchant"`). Reviewed the same day by Fable 5.2, and
fixed after the review.
- **Values per tier** come from `data/rules/enchant_tables.json`. Tier start times per patch come from
  `data/rules/neutral_tier_times.json` (`tools/build_neutral_tier_times.py`, from neutral_items.txt).
- **Compared tier against tier on the patch's own schedule** (owner: "с тиром").
  - Players swap the enchantment every time a tier opens (owner: "чары точно всегда меняют"). So an enchantment
    counts only while its tier is the current one: before its first tier and after a later tier without it, it is
    not held.
  - Both sides are laid on the NEW patch's tier times. Each tier slot lasts from its start to the next tier's start.
  - A change of the schedule itself (7.42: tier 3 at 30:00 instead of 25:00) hits every enchantment alike, so it is
    not put on each one's rows.
  - A Fable 5.2 review the same day proposed comparing by real game minutes, the old side on the old schedule. That
    cancelled Keen-eyed's tier-3 Mana Regen 1.5 → 2 against tier 3 opening later; the owner chose tier against
    tier.
- **Minutes are weighted** by the share of pro games still running (`SURVIVAL`: 1.0 at 0–15 min, 0.94 at 25, 0.64
  at 35, 0.06 at 60, 0 at 75). Only the minutes when the enchantment is held on both sides count.
- **Gold moved by a row** = price × the weighted mean of (new − old).
- **Worth of the enchantment** = the same weighted mean of its stats' gold, then the mean of before and after. It is
  the denominator, the way an item's cost is: net = 0.6 × direction × 10 × min(gold / worth, 1).
- **Penalties** are neither priced nor counted in the worth: their cost depends on the hero's role. A penalty is the
  table's flag, a red label (`#e03e2e`: the 7.42 table has no flag on them), or "penalty" in the label.
- **Labels** are cleaned of the notes' markup before the stat is read: `Attack Range <font>(Melee & Ranged)</font>`
  is attack range.
- **When the old formula is kept instead:**
  - penalty rows;
  - the enchantment has a non-penalty stat without a shop price (night vision, debuff duration, Item Potency,
    knockback reduction): its worth would come out too low. Timeless 7.42 "+5 % spell amp" scored −3.2, ten times
    an ordinary row. Alert, Tough, Timeless and Evolved are left out this way; scoring them in part waits for the
    owner's paper grades;
  - no table or no tier times for the patch (before 7.38b, 7.40, 7.42a), or no change in the minutes held on both
    sides. For example, Brawny 7.42 Slow Resist was tier 4 only, and 7.42 Brawny has no tier 4.

### How often pros use a neutral artifact or enchantment (2026-11-26)

Owner: a change weighs more when the thing is used more often.
- **Data.** `data/rules/neutral_pick_share.json` is built by `tools/build_neutral_share.py` from a per-patch export
  of the pro match database: 11 patches from 7.38 to 7.42, 8 344 matches.
- **Pick share:**
  - artifact = hero-games that picked it / hero-games that reached its tier, compared with the mean of the SAME
    tier (tier-1 shares add up to 0.99, tier-4 to 0.58; one mean over all tiers made tier-2 artifacts look 1.7×
    popular);
  - enchantment = mean over its levels of picks / hero-games that could take that level, compared with the mean of
    all enchantments. The export counts hero-games that reached the FIRST tier it is offered at, so the denominator
    of level L is scaled by reach(tier of level L) / reach(first tier). The tier of each level comes from
    neutral_items.txt.
- **Share before the change.** The previous patch's data is used, so a buff is not counted twice through the picks
  it brings (Vampiric 7.38b was halved by its own after-nerf share). The patch's own data is used only for a thing
  the previous data lacks.
- **Merged patches.** The database merges letter patches into the patch without one, so 7.38b's "before" is the
  whole 7.38 series.
- **Multiplier** (`neutral_use_multiplier`, applied in `row_scores` to net and volume):
  - √ratio, kept within 0.5 to 2;
  - then pulled toward 1 by n / (n + 200), where n = hero-games measured on.
  - Versions before 7.38 and shop items stay at ×1.
- **Effect on the build** (both changes together, against the build before them): 57 enchantment and 137 artifact
  cells changed; heroes and shop items are unchanged.
  - 7.42: Quickened 1.48 → 3.26 (+15 % evasion now on tier 3, +30 mana on tier 2), Brawny 2.72 → 1.27,
    Mystical 1.56 → 1.37, Keen-eyed 0.76 → −0.12 (Cast Range −25/−15 against Mana Regen +0.5 on tier 3).
  - Crude 7.39b 2.67 → 1.38.
  - Tests: `tests/test_enchant_gold_weights.py`.
- **Not yet checked** against the owner's paper grades. That check decides the power, the bounds and the shrink.

## Items — one scale for stats and actives (2026-09-26)

Two fixes to the item gold scale above (owner: "fix these weak spots yourself").

**1. Actives on the gold scale.** Before, an item row without a gold price (Disarm duration, "can be
dispelled") was scored on the hero scale, ~4x louder than the gold-priced stat rows of the same item, so
Heaven's Halberd 7.38 was "−1.43" almost only because of two Disarm rows. Now such rows are multiplied by
`ITEM_ABILITY_F`. The cost-minus-stats residual cannot measure what an active is worth: upgrades sell their
stats cheaper than basic items (Halberd 7.38: stats 2818 g, item 2600 g; median residual share 0.15, a
quarter of items negative). So K and F were swept on the two blind-judge samples (mean Spearman ρ):

| K \ F | 1 | 0.75 | 0.6 | 0.45 | 0.3 |
|---|---|---|---|---|---|
| 5 (old) | 0.425 | | 0.437 | | 0.421 |
| 7.5 | | | 0.442 | 0.443 | |
| 10 | 0.432 | 0.441 | **0.445** | 0.445 | 0.428 |
| 12.5 | | 0.440 | 0.445 | | |
| 15.6 | 0.431 | | 0.443 | | 0.425 |

A flat plateau (K 7.5–15.6, F 0.45–0.75); the centre K = 10, F = 0.6 is used. It reads as "20 % of an
active = 20 % of half the item" (0.2 × 0.5 × K × W = 0.6). After the price pooling below: sample 1
0.414 → 0.406, sample 2 0.436 → **0.482**, mean 0.425 → 0.444.

**2. No "prior" prices on the site's patches.** Sange/Kaya/Yasha stats (slow resistance, restoration amp,
spell amp, mana regen amp, mana-cost reduction, cast speed, status resistance) always come together in one
patch, but the family ratios change between patches. `fit_item_prices.py` now re-fits such a stat on the
pure items of this and the 3 / 6 / 10 / 15 earlier patches (older items weigh 0.85^age) until the split is
identified — confidence `pooledN`. Every version from 7.35b on is fully identified; "prior" is left only in
7.08–7.35 (not on the site). 7.41f: restoration amp 19.5 → 15.6, mana regen amp 20.3 → 15.6, mana-cost
reduction 25.3 → 18.9, spell amp 24.8 → 28.4, slow res 19.9 → 20.3 g per 1 %.

**Heaven's Halberd 7.38 now**: stats −4.2 g-rows + new +5.5 + price cut +1.77 ≈ +0.1 (the swap is fair),
Disarm dispellable −0.29, mana cost +0.36, ranged duration −0.67 → **−0.49**, a mild nerf.
Largest moves: Orb of Venom 7.38 +3.90 → +0.94, Drum 7.38 −4.71 → −2.76, Crippling Crossbow 7.41 −4.45 → −2.67,
Gleipnir 7.38 +0.81 → +2.17 (priced +200 Mana now counts next to the active), Khanda 7.38 −0.64 → −1.76.

**Row cap = the whole item.** `ITEM_ROW_CAP` is now a share of the item's cost (1.0 = |gold| = cost), not a
score: at K = 10 the old cap (5.0 score) clipped half an item, so Orb of Corrosion 7.38's "+8 Agility" and
"−25 Attack Speed" both read 3.00 and cancelled out (net −3.04 → −3.84).

**3. Against what pros did** (OpenDota Explorer, pro matches `leagueid > 0`, final inventory; 21-day window
before vs after each patch, min 14 days, capped by the neighbouring patch; 18 patches 7.38–7.41f; data and
query in `outputs/item-winrate-20260926/`). Item cells with ≥ 30 games on both sides, |score| > 0.05:

| | n | ρ(score, Δlog pick share) | ρ(score, Δ win rate) | same sign, |score| ≥ 1 and share moved ≥ 20 % |
|---|---|---|---|---|
| K 5 / F 1 (before) | 277 | +0.208 | −0.052 | 0.65 (n 31) |
| K 10 / F 0.6 (now) | 285 | +0.203 | −0.057 | 0.62 (n 16) |

Every K/F of the sweep lands at +0.19…+0.22: pro pick share cannot choose the scale, it only confirms the
direction (weakly, p ≈ 0.001). Win rate of the item's holders says nothing (a nerfed item is bought only
where it wins). Where pros disagree most — Heaven's Halberd 7.38 (−0.49, pick share ×4.4), Orb of Corrosion
7.38 (−3.84, ×3.3), Crippling Crossbow 7.41 (−2.67, ×2.1) — the model prices stats and price in gold at
parity, while pros reward a cheaper item that fits more builds, and a reworked passive/active (REWORK row)
scores 0. That is what the score measures (power per gold), not popularity; the gap is documented, not tuned.

## Item reworks — what Valve's own data can and cannot tell (2026-09-26)

Owner: score REWORK rows, and learn Valve's logic from all patches, not only from pro purchases.
KV history of every purchasable item 7.08 → 7.41f (118 versions, `tools/fit_item_prices.py` parser):
1366 item changes, 207 of them reworks (an ability field added or removed). Three candidate "developer
logic" signals were tested; none can give a rework its direction:

| signal | idea | result |
|---|---|---|
| Valve's follow-up | a change Valve over-tuned is corrected next | next change vs this one: ρ +0.14 (next 1), −0.04 (next 3), −0.03 (next 6). After a rework Valve nerfs 45–51 %, buffs 46–52 %: a coin |
| implied ability price | ability = item cost − stat gold (the method of "Шиз поясняет. Системы уравнений и стоимость статов в Dota 2", SHIZ, youtube A-OLKDD6EyE — same least squares as ours; his 7.35 prices str 80 / agi, int 77 / AS 28 / armor 127 / damage 58 / MS 11 vs ours for 7.35d 86.7 / 77, 82.5 / 26.8 / 127.5 / 56.3 / 11.1 — within 10 %) | its change vs pro buy share after reworks 7.38+: ρ −0.11 (n 37). Valve priced Khanda's new Empower Spell +34 % of the item; pros bought it ×0.11. Price = intent, not outcome. Upgrades also sell stats cheaper than basic items, so the residual is negative for a quarter of items |
| Valve's exchange rates | a number change + a price change in the same patch compensate each other → gold per % of cooldown, duration… | 79 such co-changes; the price moves WITH the ability (buff + price up) in only 30. Valve stacks same-direction changes, it does not compensate — no rate can be read |

The one consistent Valve system is the stat pricing of simple items (already used). So a rework's
direction is measured, like talent replacements (signal K):

**Signal R** (`rework_adoption_net`): a Tier 1–2 pro match database (22 k matches since 2024),
share of player-games that BOUGHT the item, 21 days before vs after the patch (`tools/fetch_item_adoption.py`
→ `data/rules/item_adoption.json`, 25 patch windows 7.35c–7.41f). On 171 non-rework item cells the item net
explains it as dlog = 0.41 × net + 0.13 (ρ **0.32**; OpenDota final inventory, all pro leagues: 0.20 — the match database
is the better source for these patches, OpenDota only for years before 2024). At the end of an item block the
REWORK rows get (dlog − 0.41 × net − 0.13), minus the 0.21 meta noise, / 0.41, × n / (n + 100) buyers, capped
±3. Changed cells: Orb of Corrosion 7.38 −3.84 → −0.84 (bought ×2.85 despite ~1000 g of stats lost: the new
Corrosion), Drum of Endurance 7.38 −2.76 → −0.90, Mask of Madness 7.41e −0.80 → −0.33, Shiva's Guard 7.39
0 → −0.29, Consecrated Wraps 7.41b −1.08 → −1.10; the other 8 reworks with data are within the noise.
Against OpenDota (independent): ρ 0.202 → 0.207. Patches without a match database window (the newest patch until ~5 days of games;
7.41 has one since 2026-11-10: a sub-patch days later is joined to it, see "Audit 2026-11-10") keep REWORK = 0 until `tools/refresh_weights_data.py` runs.

### Signal R for heroes (2026-09-26)

Same method for a hero's REWORK rows (reworked abilities, facets, innates, talent replacements signal K
could not measure): share of Tier 1–2 player-games ON the hero, 21 days before vs after
(`data/rules/hero_adoption.json`, same tool). On 577 non-rework hero cells: dlog = 0.135 × net + 0.095,
ρ 0.27, meta noise 0.36 (heroes move more with the meta than items).

**Trust in the sample** is the harmonic mean of the before / after counts, n / (n + 50) (items too, instead
of the sum): 7.38 had ~100 Tier 1–2 matches in its after window, so a hero with 18 games before and 2 after is
barely moved.

**Is the unexplained shift real?** Independent halves of the windows (first vs second half of both the before
and the after window, no shared matches): ρ 0.55 items, 0.43 heroes — mostly signal, not noise.
**Out of sample** (signal R from half A, tested against half B, rework cells only): items ρ 0.19 → **0.57**
(n 11), heroes −0.08 → **+0.19** (n 53).

Heroes changed: 56 of 1224 cells, e.g. 7.38 Dark Seer +1.94 → +4.94, Jakiro +0.32 → +3.32, Storm Spirit
0 → +2.71, Marci −1.15 → +1.85, Clockwerk −0.57 → −2.56; 7.38c Batrider +5.56 → +2.56.

## Hero damage rows counted once (2026-09-26)

Owner, Dark Seer 7.38: "Base Damage increased by 26" is not a change of its own — 7.38 lowered the Universal
damage per attribute 0.7 → 0.45 (and Dark Seer went Universal → Intelligence), and base damage was raised to
make up for it. The damage the hero really has is "Damage at level 1" (base + attributes × multiplier) and
"Damage at level 30"; "Damage gain per level" is (L30 − L1) / 29, the L30 row again. Rule
(`_note_damage_row` / `_flush_damage_rows`, end of the hero block): with an L1 or L30 row in the block the
Base Damage row is taken back out of the net and volume; with an L30 row the gain row is too. A Base Damage
change with no L1/L30 row still counts. The rows stay on the page and in the tag tallies.
Since 2026-10-04 a "Damage at level 1" line usually sits in its base attribute / base damage row's (?)
(content-rules.md); `_score_folded_damage` scores that note exactly like the br() row it was (no tag, so the
tag tallies count one row less) and still marks the block's L1, so the Base Damage drop above is unchanged. The ~30
notes that were already folded before (e.g. Broodmother 7.41b) now score the same way — before, they weighed 0.
Effect: 76 hero cells; hero net vs Tier 1–2 pick share ρ 0.250 → 0.253 (signal R constants unchanged).
Dark Seer 7.38 rows: +1.80 base, +1.00 L1, −1.85 gain, −1.80 L30 = −0.85 → L1 + L30 = −0.80 (the base and
gain rows nearly cancelled); with signal R +4.94 → +4.99. Largest moves: Lifestealer 7.41 +9.26 → +7.46,
Dawnbreaker 7.41 +2.54 → +1.33, Earth Spirit 7.40 −3.15 → −1.95, Spectre 7.38 +2.88 → +1.76, Dark Willow
7.38 +0.57 → −0.47.

## Hero row audit (2026-09-26)

Audit of all 4605 hero rows 7.38–7.41f (owner: "what else can be wrong with heroes?"): no BUFF row with a
negative score or the reverse; no other "base + at level N" pairs; 4 cells of 655 strongly against the pro
pick share. Found and fixed, each checked on the two blind-judge samples (mean ρ):

| rule | example | mean ρ |
|---|---|---|
| before | | 0.444 |
| seconds: \|Δ\| ≤ 1 s → ×0.6 (after the 0.25 / 0.5 s steps) | Morph Replicate cooldown 1 s → 2 s: −3.60, the heaviest hero row | 0.469 |
| + both values ≤ 2 s → another ×0.6 | Jakiro linger 2 s → 1 s, Brewed Up 1 s → 2 s | 0.486 |
| + niche target (building, structure, tower, sub-ability, illusion, creep, neutral, Roshan) ×0.5 | Skeleton Building Damage penalty 25 % → 75 %: −3.63 | **0.493** |
| rejected: radius \|Δ\| < 50 ×0.5 | Dragon Knight AoE 25 → 50 | 0.439 |
| rejected: coefficients ≤ 2 ×0.6 | AoE per Intelligence 0.4 → 0.7 | 0.437 |

Neighbouring thresholds give 0.479–0.489 (a plateau, not a spike); hero net vs pick share 0.311 → 0.313.
Also: "Leash pull strength growth" was typed as the Strength attribute — "pull / push / slow / effect
strength" no longer is.

**Rows without any number** (115 hero rows: "Toggling is no longer disabled by silence") were scored by
the bare type weight. A blind grading of those 115 mixed with 60 numbered rows (Sonnet judge, grades 1–5,
`judge3/` in the session scratchpad): they average grade 2.37 vs 2.17 for the numbered ones while the model gave
them half the score (0.46 vs 0.82). `NUMBERLESS_W = 2`: ρ on the 175 rows 0.341 → 0.465 (plateau ×2–2.25).

Checked and left as they are:
- **A value that becomes 0 at max level** ("Mana Cost 225 → 220/110/0", +3.63): the row is in blind sample 2
  and both judges gave it 3 and 4, among their highest grades. Removing an ultimate's mana cost is a big buff.
- **Signal R cap ±3 for heroes**: out of sample (R from half A vs pick share in half B) more R always predicts
  better (cap 1 → 3 → 6: ρ 0.12 → 0.27 → 0.30), but that test compares popularity with popularity. The cap is a
  choice of how much of a hero's score may come from popularity, not something the data sets. Kept.

## Backtest (docs/weights-review.md E.8.1) — 2026-09-16

11 408 numeric hero events 7.08→7.41e. "Reverted" = same parameter moved the other way within 8 patches (base rate 6.0 %).

| quintile of row score | revert rate |
|---|---|
| Q1 (≈0.15) | 4.2 % |
| Q3 (≈0.47) | 5.3 % |
| Q5 (≈1.35) | **10.3 %** |

Monotone, ×2.5 from Q1 to Q5; raw |%| alone gives 4.0 → 9.2 %, the type weight alone 4.6 → 7.2 %. So the
score carries real (if modest) information beyond the counter. `corr(w, buff−nerf)` per cell is still 0.85 —
the number is dominated by how many rows Valve wrote; volume `v` is the honest place for that.

## Agreement test (review E.8.2) — 2026-09-17

120 buff/nerf rows, stratified by |score| quintile, graded BLIND (no scores shown) on a 1–5 impact scale by
an independent judge (LLM analyst persona; the owner can re-grade the same file `outputs/agreement_blind.json`).
Grades: 1 ×23, 2 ×64, 3 ×29, 4 ×3, 5 ×1. **Spearman ρ(|score|, grade) = 0.21** — weak. Median |score| by
grade: 0.45 / 0.90 / 0.82 / 0.44 / 1.33 — no monotone rise above grade 2.

Where the model and the judge disagree most:
- **Tiny absolute changes with big %**: Riki slow 0.4 s → 0.5 s (+25 %) = 1.42, Luna/PA level-10 talents
  +0.1 s = 1.1–1.2 — judge: 1. The % scale has no notion of "0.1 s is nothing".
- **Core mechanics the text does not flag**: Meepo clone stats 85 → 90 % (+6 %) = 0.12, Morphling shift rate
  −20 % = 0.39, Underlord aura reduction +33 % = 0.37 — judge: 3–4.
- **Base stats**: Spectre BAT 1.7 → 1.8 = 0.52 (one Valve step), judge 4 (carry DPS all game).

Conclusion: the score measures *how large the edit is relative to the parameter*, not *how much the hero
changes*. The revert backtest says that is still predictive of Valve's own follow-ups (Q1→Q5 4.6 → 11.2 %),
but it is not "impact". Candidate fixes (need a decision): an absolute floor per unit (durations < 0.5 s,
talent deltas below one typical step → ×0.5); a per-ability importance prior (ultimates already ×1.3; core
passives/innates could get a manual list); re-grade by the owner to confirm the judge.

### Follow-up applied 2026-09-17 — absolute floor (decision delegated to Claude)

A big % of a tiny number is still tiny: rows whose max-rank change is **< 0.25 s → ×0.35**, **< 0.5 s → ×0.5**,
or **< 2 percentage points → ×0.5** (`_small_change_damp`). With the floor and the correct base-stat context
the same 120 rows give **ρ = 0.34** (was 0.21). A manual "core mechanics" list was rejected as subjective;
the owner re-grading the blind file remains the way to check the judge.

### Skill priority — objective "how central is the ability" (2026-09-17)

The fill-in table idea was dropped (the owner: inconvenient, should be math). Instead: how pros actually skill
the hero (since 2026-12-12 from the pro match database only, per patch — see below). `tools/fetch_skill_priority.py`
then asked the OpenDota explorer for the skill points put into each
ability within the first 10 upgrades (pro matches, last 120 days; 387 abilities, 127 heroes), and turns the
share among basic abilities into a multiplier `clamp(1 + 1.5·(share − 1/n), 0.7, 1.3)` →
`data/rules/ability_priority.json`. Examples: Anti-Mage Blink 1.18 / Mana Break 1.11 / Counterspell 0.72;
Meepo Poof 1.25 / Earthbind 0.70; Riki Smoke Screen 0.70. Ultimates keep ×1.3, innates/facets 1.0.
Effect on the blind-judge agreement: none (ρ 0.338 → 0.337) — kept because it is objective and cheap;
re-run the script after big meta shifts.

## Signal K — talents: what pros pick and why (2026-09-18)

Data: OpenDota explorer, pro matches, one query per patch window — **4.9 M talent picks with wins over 116
versions** (7.08 → 7.41e); talent pairs of every version from KV (56 512); per talent the modified ability
parameter and its base value (relative boost). Scripts `k_talent_*.py` live with the model in
`outputs/valve-revealed-weights-20260915/`.

**Can the "importance" of a talent be learned from features?** Bradley–Terry model
`P(A over B) = σ(f(A) − f(B))`, f linear in effect type, log relative boost, "modifies the ultimate",
pro skill priority of the modified ability, generic stat gold value. 4 672 matchups with ≥ 40 picks, time
split at 7.36:

| model | majority-side accuracy (test) | Spearman |
|---|---|---|
| coin flip | 0.46 | 0.03 |
| effect type only | 0.51 | 0.04 |
| full model | **0.56** | 0.12 |

So only weakly — Valve builds pairs to be close, and the choice is mostly hero- and game-specific. What the
model does explain (logit units, +0.4 ≈ 60/40):
- **target_priority +0.66** — a talent that boosts the ability pros max first is picked far more;
- liked types: cast range +0.61, charges +0.23, attack speed +0.19; disliked: slow −0.37, move speed −0.29,
  lifesteal −0.28, armor/evasion −0.22, base damage −0.21;
- **size of the relative boost ≈ 0** — numbers inside a pair are already balanced by Valve;
- **pick share ≠ strength**: over 2 319 pairs with ≥ 100 picks a side, corr(pick share, win-rate gap) =
  **−0.28**; the less popular talent wins more (it is taken when it fits), mean |gap| 4.2 pp.

**What is used on the site:** not the model, but measured / structural facts per changed talent tier
(`data/rules/talent_tiers.json`, 2 469 tiers in history, 282 in annotated patches):
1. **Measured share shift** (single-side replacements, ≥ 30 pro picks before and after; 1 542 in history, 225
   annotated): shift of the pro pick share of the replaced slot against the unchanged sibling;
   `net = 0.4 × talent context × sign × min(|Δshare| / 0.2, 3)`.
2. **Level moves** (422 tiers, 104 annotated): the new talent existed in the previous version at another
   level with the same meaning (same effect type and ability — Valve reuses talent slugs, so the meaning is
   checked): earlier = the hero gets the effect sooner = buff, later = nerf; `0.5 × type weight` per level
   step, capped at ±1.5. Used when (1) is missing, which covers replacements of **both sides** (13 annotated).
3. The tier total is split between the tier's "replaced with" rows (1 or 2).
4. **Value of the talents themselves** (2026-09-26, owner: "not only picks, the values too";
   `talent_value_steps` in patch/weights.py). Valve's exchange rate between a talent's size and its level:
   ~**1.43× of the same effect per level step** (generic ladders over all patches: HP 200/325/450/600,
   STR 8/14/20/35, move speed 20/30/40; `data/rules/talent_norms.json`, exported by `k_talent_tiers.py`).
   Per SWAP row, in level steps (+ = buff): (a) the new effect was at ANOTHER level in the same patch (another
   row's old talent): `(old level − new level) / 5 + log(new / old number) / log 1.43` — Bounty Hunter 7.41f
   "+250 Shuriken Toss Damage" at 25 → "+190" at 20 = +1 − 0.77 = **+0.23**, Track Shared Vision 20 → 25 = −1;
   capped at ±2; (b) both talents generic (+HP, +Armor …): each against Valve's usual size at that level.
   `net = steps × 0.5 × type weight` (±1.5). With a measured share shift both count half; otherwise the value
   replaces the old level-move rule. 129 of 455 annotated SWAP rows get a value (125 moves, 4 generic).
Still 0: both sides replaced by brand-new talents (266 in history, 33 annotated tiers with nothing), and thin
data (Chaos Knight 7.40 level 25: 17 picks after).

**Rejected absolute measures** (tested so both-side replacements could be scored): (a) *tier pick timing* — the
average upgrade number at which the tier's talents are taken, relative to all heroes in the same window; (b)
*tier win rate* relative to the hero's level-10 tier. Validation on 900 talent VALUE buffs/nerfs with
unchanged slugs: after a buff the tier is taken earlier in 52 % of cases vs 51 % after a nerf, and the
relative win rate rises in 47 % vs 53 % — no signal in pro data, so neither is used.

## 2026-09-18 — second blind sample, soft ceiling, data sources

**Second agreement test.** New non-overlapping stratified sample of 120 rows, two independent blind judges
(different models, different personas): model vs judge A ρ = 0.40, vs judge B ρ = 0.37, vs their mean
**0.43**; judge A vs judge B **0.55**. So the model reaches about three quarters of the agreement two human-
style judges have with each other. First sample (one judge): 0.34.

**Soft ceiling for one row** (`_compress`): linear up to 1.0 (a typical change), logarithmic above —
1.5 → 1.41, 2 → 1.69, 3 → 2.10, 6 → 2.79; replaces the hard cap 3 for % rows. A halved niche parameter no
longer outweighs a real nerf (Treant 7.41f −7.2 → −6.0). Agreement unchanged (0.33 → 0.35, 0.44 → 0.43).

**Can we live without OpenDota? Mostly.** The match database (Tier 1–2, 2024+) has `ability_builds`.
Skill priority from the match database vs OpenDota: r = 0.97 on common abilities (120 d). Talent picks for one window
(7.39e): r = 0.87, but the match database has ~9× fewer picks (20.8 k vs 181.7 k), so fewer talent tiers pass the
≥ 30-pick threshold. Two limits: the match database starts in 2024 (history before that stays on the cached OpenDota
pull, one-off), and the match database currently records builds for only 97 of 127 heroes —
until fixed, those 30 heroes are topped up from OpenDota. Refresh: `tools/refresh_weights_data.py`
(workflow Step 2c).

**2026-12-12: only the match database (the owner: no OpenDota at all), and a skill table per patch.**
`tools/fetch_skill_priority.py` has no OpenDota code left (the builds gap is closed: 127 heroes come from the
match database). Besides the last-year table (`abilities`) it writes `by_patch`: how pros skilled each hero in the
21 days BEFORE a patch (windows of `tools/fetch_item_adoption.py`; 28 patches 7.35c–7.42, 4–200 abilities each:
a hero needs 200 skill points in the window). `weights.ability_priority(slug, version)` takes the patch's own
table, else the last year, else 1.0 — a 7.37 change is weighed by how central the ability was in 7.37, not today.
Effect on the built pages: 853 of 8 442 rows move, every patch total within ±1.4 % (biggest rows: 7.41 Breathe
Fire ×1.14 → ×0.74, 7.37 Scorpion Strike ×0.70 → ×1.21). The talent picks before 2024 (89 windows of the old
one-off pull) are dropped too: `talent_picks.json` keeps only the match database's 31 windows (7.35c+), and
`talent_tiers.json` has 194 measured shifts. No annotated row used the old ones (the pages before 7.37 are 7.08
only), so the built pages did not move; a future page of 7.09–7.36 weighs talent swaps by level moves alone.

**2026-12-25: a hero's kit is its own slots only** (found by NuraliSahatow, PR 23). Doom's file lists the creep
abilities Devour can take, and the match database logs the devoured one as a level-up, so
`satyr_soulstealer_mana_burn` and the empty slot `doom_bringer_empty2` counted as his basic abilities in 11 patch
tables (7.35d–7.41f): Infernal Blade ×0.80–0.89 instead of ×0.70–0.71. `fetch_skill_priority.kit_abilities` reads
only the "AbilityN" keys of the hero block itself, without empty slots. Only Doom moved.

**2026-12-12: Valve's own build suggestions are not a patch signal.** Replays of the match database carry Valve's
in-game suggestions for Dota Plus players (which ability to skill, with weights). Pilot, 7.37–7.42, up to 400
matches a side of each 21-day window: Valve's share of an ability (mean weight over the decision points before
15:00) before vs after the patch, against the row's net on 332 changed abilities. Sign agrees in 48 %, Spearman
+0.03 (95 % −0.11 … +0.11) — no signal; the big moves are kit reworks (7.41 Feast 0 → 0.41), not strength. The
pros' own skill-share shift is no better (−0.17, n 181). Valve's level does agree with the pros' (+0.42), so its
model is sane, it just answers "what to skill", not "how strong". Not used. Scripts kept outside the repository.

## Audit 2026-09-25 — bugs fixed

Every scored row of the 20 annotated patches (7.08, 7.38 → 7.41f; 6 273 scored records) was dumped with its
type, context and score and read by type, by largest score and at random. Fixed:

| symptom | cause | fix |
|---|---|---|
| Tormentor "First Spawn Time 15:00 → 20:00" ×1.3; enchantment rows ×0.76–1.3 | `current_ability_slug` was reset only by `hero_header`: units / items / enchantments / Spirit Bear inherited the previous hero's last ability (ultimate ×1.3 or skill-priority multiplier); 47 scored rows | every entity block resets it (`_open_block`); `ability_change` sets the slug of its own ability |
| reworked abilities, new / reworked facets, item property panes moved neither `w` nor `v` (Solar Crest 7.41, Mage Slayer 7.38: no score at all) | `ability_change`, `new_facet`, `facet_change`, `properties_change` tallied tags with scores (0, 0) — 260 records | scored like the equivalent `li()` rows (`_dyn_record_card`) |
| "Cooldown 30/25/20/15s → 24/21/18/15s" damped ×0.35 as a "tiny change" | the absolute floor read the LAST level (unchanged), the magnitude the last CHANGED level | floor uses the last level that changed |
| "Recipe cost 600 → 400. Total cost unchanged" = ±1.26 (Battle Fury, Orchid, Glimmer 7.41, Witch Blade, Skadi, Halberd …) | total unchanged → recipe % on the hero formula | 0 |
| "Cost 50 → 60" (Clarity) 1.07 vs "Total cost 50 → 60" 0.50 | basic-item cost and recipe-only rows missed the gold scale | same gold delta |
| Glimmer active MS priced as the item's MS stat (−1.10), dominated creep speed (−0.47), Arctic Blast damage (+1.13), Corrosion armor reduction (−0.80) | gold pricing matched the stat keyword anywhere in the parameter name | only the item's own stat line is priced |
| spell "Base Damage" / ability "Move Speed" valued ~2× | signal J inflated by hero base stats (see Signal J refit) | refit |
| "Turn/Cast Speed Manipulation" → move speed, "Attack Rate" → other, a spell's "Health Cost" → gold cost (5 % typical) | classifier gaps | turn_rate / cast_point / attack_speed / health |
| matrix, "Hide old" on: the first visible cell drew a riser from the hidden column's (clipped) level | `dynDrawRowLines` read hidden neighbours | hidden neighbour = axis |

Checked and fine: ultimates are read correctly from the 7.41f KV layout (151 = every
`ABILITY_TYPE_ULTIMATE` in the files, same as 7.41e); every `_dynamics.json` entity is in its roster and every
patch key is in the patch list; signs come from the page tags and agree with `b()`.

**Measured** (blind-judge samples, Spearman ρ of |score| vs grade; judge mean for sample 2):

| | sample 1 (1 judge) | sample 2 (2 judges) |
|---|---|---|
| before | 0.346 | 0.426 |
| J refit only | 0.377 | 0.452 |
| all fixes | **0.402** | **0.461** |

`corr(w, buff − nerf)` per cell 0.839 → 0.850 (the property panes add buff/nerf rows that were 0 before).
Tried and **not** applied (no clear gain): "barrier" → health (ρ +0.003 / 0), count words ("number of",
"bounces", "jumps", "targets") → charges (ρ −0.009 / +0.011). The unclassified share of buff/nerf rows is 4.2 %.

Known data gaps (not code): `data/stats/7.39c|7.41/items.json` are pre-patch copies (17 "Total cost" rows
disagree with the note), so item costs of those versions are the old ones; `talent_tiers.json` has no 7.41f
tiers yet (run `tools/refresh_weights_data.py`).

## Matrix chart (heroes_dyn / items_dyn)

One **smooth wave** per row (owner 2026-11-24, "variant B"), one SVG over the whole row, the row's middle
is zero: a changed patch is a hump up (buff) or dip down (nerf) through its cell centre, a quiet patch sits on
the zero line, so the line never breaks. **Colour = that patch's change**, never the side of the axis (owner:
colours by side made Abaddon look different in every variant): the coloured piece runs down to zero at a
quiet neighbour's centre or meets a changed neighbour half way; quiet stretches are a neutral grey line, no
fill. **Linear per-row scale over the VISIBLE columns only** (row max |w|, at least 1.5, = half cell): 2.0 is
exactly twice as high as 1.0. Redrawn after every layout pass ("Hide old", resize). History of rejected
variants: bars v1, sqrt line, cumulative line (twice, last 2026-11-24), bars v2 with a volume band, step line
(broke at every quiet patch).

## Open / next
1. ~~Items in gold~~ done; every stat priced 2026-09-25 (section "Item prices").
2. ~~Signal J~~ done (now the main source for % rows).
3. ~~Formula rows (F.6)~~ done: per-level rows take the |%| of the last non-zero level (max rank) when its direction agrees with the row's tag; when `b()` flipped the tag by the average (front-/back-loaded, early-game cut, flatten) all levels are averaged.
4. ~~Agreement test~~ done (ρ = 0.21, see above) — follow-ups pending decision.
5. Niche parameters hitting the cap (e.g. "invisibility linger 2s→1s" = −1.83 for Treant 7.41f): consider a lower cap or per-type caps.
6. Item gold scale vs hero scale: a typical Valve item change (6.4 % of the item) scores 0.19, a typical hero
   change ~1.0 — within one item an active's J-scored row outweighs its stat rows 4:1. Decide whether to
   calibrate (K = 15.6) or keep 20 % = 1.0.
7. Reworked items whose old stats the notes do not list (Revenant's Brooch 7.38) count only the price cut from
   the components panel; the KV has both stat sets (`tools/fit_item_prices.py` parses them) if a KV-based value
   change is wanted.


## DEL and NEW rows (2026-09-27)

**Problem.** Every sole NEW/DEL row was `±0.5 × weight × context`, numbers ignored: median |net| 0.20 against 0.61
for buff/nerf; "Removed Chain Lightning ability" (−0.12) weighed less than "No longer deals bonus damage to
creeps" (−0.19).

**Evidence.**
1. Blind judge (Sonnet, analyst persona), 200 rows: 100 DEL by kind, 40 NEW, 60 buff/nerf anchors by |score|
   quintile (scratchpad `del_judge_*`). Judge vs model on the anchors ρ 0.43 — as the earlier judges. Mean grade:
   whole ability/facet/item removed 4.25, Aghanim's upgrade lost 3.22, part of an effect 3.07, NEW 2.83, nerf 2.36,
   use restriction 1.88, buff 1.80, lost target class (creeps, illusions, invulnerable) 1.60. Current scores vs
   grades: ρ −0.21 on all 200, −0.13 inside DEL/NEW.
2. Devil's advocate (separate agent, read-only) + pro adoption (the match database, 21 days, non-rework cells, bootstrap):
   for heroes one DEL row moves pick share like ~2.4 buff/nerf rows (CI 1.15–4.5), a NEW row ~3.2; items: no signal.

**Done** (`_sole_new_del` in patch/weights.py):
- heroes / units: sole NEW/DEL direction 0.5 → **1.0**; a lost/gained effect that acts ON a niche target
  ("to/against/by creeps, illusions, buildings", invulnerable, Debuff Immune) × `NICHE_W` 0.5;
- a whole ability / facet / innate — the "Removed X ability / facet" row and the card of a new one (empty text) —
  `weight(other) × WHOLE_W 2 × context` on BOTH sides (facet context 0.8), so a replaced facet nets 0 and an
  unreplaced removal stays a clear nerf;
- items / enchantments leaving the game ("Item cycled out", "removed from the game", "Removed") → 0 net, volume
  only: nobody holds a weaker item;
- items otherwise unchanged (±0.5; priced stats in gold as before) — until 2026-11-11: ×2, see "Audit 2026-11-10".

Result: inside DEL/NEW ρ −0.13 → **0.30**, all 200 rows −0.21 → 0.19; hero median |net| DEL 0.46, NEW 0.56.
Signal R: the hero adoption fit on the new nets moves slope 0.129 → 0.132 (ρ 0.264 → 0.273) — kept, not refitted.

**Rejected (devil's advocate, confirmed by the judge):**
- *A number in a DEL row = that value going to 0 (−100 %)*: constant, so the number never matters; 38 of 50 numbered
  hero DEL rows would land above the 95th percentile of nerfs; 11 of the numbers are multipliers / targets
  ("to 100/110/120 %", "1.25x"), 7 unrelated ("Level 25 Talent"). Judge ρ inside DEL/NEW 0.18 → 0.11.
- *An item's ability value = cost − priced stats*: negative for about a third of items (Khanda −143 g, Brooch −235 g),
  shared between abilities (Gleipnir), and an accounting identity with the stat + price rows (the item's score
  becomes minus its new ability). Fixed weight beats it on the judge (0.22 vs 0.18).
- Doubling item DEL/NEW: no evidence either way (adoption CI −2.0 … 7.7).

**Replacements (2026-09-27, `_flush_cell_rows` in patch/elements.py).** By text a replacement has no direction —
owner: "a replaced facet can be better or worse". So it nets 0 and **signal R** (the pro pick-share shift the hero's
other rows don't explain) gives it one where the match database has the patch (7.35c+); before that it stays 0 ("unknown"):
- a whole ability / facet / innate removed and one added in the same hero block (±WHOLE_W cancel) → R;
- an Aghanim's Shard/Scepter upgrade moved to another ability: the "no longer upgraded with" DEL is cancelled by
  its NEW partner or set to 0 next to a "… reworked" REWORK partner → R (Legion Commander, Wraith King 7.41 …);
- a DEL row naming an ability the same block removes whole counts once (Anti-Mage 7.40 Counterspell Ally);
- a neutral item entering the pool ("Now is a Tier N Neutral Artifact", 17 rows) = 0 net, mirror of "cycled out";
  brand-new items are "is-new" blocks and were 0 already (`_item_debut` guards the rest).
34 hero cells changed.

## Gradient boosting checked (2026-11-05)

Question (owner): could XGBoost learn the weights better? Walk-forward test on every patch window in time order: 734 hero
cells, 16 windows tested (7.38 → 7.41f), each predicted only from windows before it with one window left out as a gap
(the "after" of one patch and the "before" of the next share matches); signal R taken out of `w` (it is fitted on the
same pick shifts). Weighted Spearman ρ with the 21-day pick-share shift, mean over windows, 95 % bootstrap over windows:

| model | mean ρ | 95 % |
|---|---|---|
| site formula (w without R) | 0.137 | 0.017 … 0.244 |
| ridge, all cell features (counts and sizes by type, context shares, w, v) | 0.039 | −0.058 … 0.137 |
| XGBoost, same features | 0.079 | −0.025 … 0.194 |
| XGBoost, w only | 0.161 | 0.068 … 0.250 |
| XGBoost − ridge | +0.040 | −0.038 … +0.113 |
| XGBoost − formula | −0.058 | −0.136 … +0.017 |

No real gain (the bar was +0.08 over ridge with the interval clear of 0). More features only add noise: XGBoost fits 0.45
in-sample and 0.08 on new patches. In 4 of 16 windows even the formula goes the other way (7.39c −0.37). The site needs a
weight per row, which an additive (linear) score gives and trees do not. Not adopted; Fable 5.1's independent read agreed.
Scripts and per-window numbers were kept outside the repository (session scratchpad).

## Audit 2026-11-10 — mana costs, mixed rescales, own illusions, 7.41 signal R

Every scored row of the 24 annotated patches (7.08, 7.37 → 7.41f; 7001 rows) was dumped with its type, context
and score. New blind sample: 200 hero buff/nerf rows, stratified by the classes under suspicion (60 anchors,
40 mixed rescales, 35 mana costs, 25 talents, 25 illusion / creep / building rows, 15 "per X" coefficients),
graded 1–5 by two independent judges (Sonnet, pro analyst and Immortal coach personas; judge vs judge ρ 0.68).
"Over-rated" = (class mean |score| / anchor mean) ÷ (class mean grade / anchor mean); 1.00 = fair.

| class | over-rated before | after | ρ inside the class before → after |
|---|---|---|---|
| mana cost | 1.98× | 1.18× | 0.65 → 0.64 |
| mixed rescale (some levels up, some down) | 1.27× | 1.03× | −0.14 → +0.15 |
| illusion / creep / building rows | 0.60× | 0.88× | −0.01 → +0.24 |
| talents | 1.16× | unchanged | 0.19 |
| "per X" coefficients | 1.19× | unchanged | 0.52 |

Agreement (Spearman ρ of |score| vs grade): new sample **0.245 → 0.418**; the 2026-09-17 sample (another judge,
97 hero rows matched) **0.446 → 0.486** — the fixes were chosen on the new sample and checked on the old one.

1. **Hero mana costs ×0.5** (`MANA_COST_F`, ×0.35 since item 10 below): signal J values +1 % of a mana cost at 1.35, more than cooldown
   (1.17); the judges put mana-cost rows well below cooldown and damage rows. "Mana Cost decreased from 25 to 0"
   +2.96 → +2.35; Timbersaw 7.41a (two Chakram mana rows) +5.75 → +4.12. Items already price mana in gold.
2. **Mixed rescales** (`_row_pcts`, `MIXED_MIN_SHARE`): when some levels gained and others lost, the size is the
   net change over the levels (mean of the signed %), never less than half the max-rank step. Before it was the
   max rank alone: Tiny 7.38c "Movement Speed Bonus 10/20/30 → 15" (+50 / −25 / −50) −2.64 → −1.74.
3. **Own illusions are not niche** (`_NICHE_RE`): ×0.5 stays for buildings, towers, Roshan, creeps, neutrals, a
   sub-ability, and for illusions only as the target ("damage to illusions", "illusion vision"). Terrorblade
   7.40 "Illusion Damage 30/40/50/60 % → 20/25/30/35 %" −1.03 → −2.07; Phantom Lancer 7.37 −4.83 → −7.83.
4. **Vision radius is vision** (classifier): "Trap vision radius 400 → 250" was a radius (−2.40), now −0.26.
5. **Signal R for 7.41** (`tools/fetch_item_adoption.py windows()`): 7.41a came 4 days after 7.41, so 7.41 had
   no after-window (≥ 5 days) and its 67 reworked hero cells and 22 item cells had no direction while every
   other patch's reworks had one. A sub-patch less than 5 days later is now joined: the window runs on past it
   (7.41: 21 days before, 14 after, 2589 / 1888 player-games); the sub-patch has no window of its own. The
   refresh also picked up the 7.39 date fix (22.05.2025) and a few re-counted matches (±10 games).

Effect: 351 cells move by more than 0.1 (344 hero, 7 item), 59 of them in 7.41. Largest: 7.41 Tiny +6.13 →
+1.53 and Warlock +5.58 → +1.20 (signal R: their pick share rose far less than their rows promise), 7.37
Phantom Lancer −4.83 → −7.83, 7.41 Monkey King +0.13 → +2.60, 7.39c Templar Assassin −2.85 → −0.71.
`corr(w, buff − nerf)` 0.817 → 0.811.

Checked and fine: identical rows of different heroes weigh the same (the only spread is skill priority); no
BUFF row with a negative score or the reverse; item gold scale differences between items are by design (the same
+25 Attack Speed is 4.24 on Orb of Corrosion and 0.77 on Gleipnir: a share of the item's cost).
Signal R's fit was then redone on the new nets (below).

### 2026-11-11 — talents, item effects, signal R refit

6. **Talent numbers ×0.6** (`TALENT_VALUE_F`, buff/nerf rows with a talent context; SWAP rows untouched). The % of
   "Level 20 Talent: Crippling Fear DPS +20 → +40" is of the talent, not of the ability, so it read like a doubled
   spell. Measuring it against the ability's own value was the plan, but both blind samples grade almost every such
   row 1 of 5 whatever its size (25 + 12 rows), so there is no ranking to gain — only the level. Agreement rises
   steadily as talents go down (to ×0.35); ×0.6 sits between that and the mean-calibrated ×0.85. New sample 0.418 →
   0.471, old sample 0.486 → 0.541. Night Stalker 7.40 "Crippling Fear DPS +20 → +40" +1.84 → +1.10.
7. **Item effects gained / lost** (`ITEM_DELNEW_W` 2, `_sole_new_del`). A blind sample of 125 item rows (two Sonnet
   judges, ρ 0.74 between them; scratchpad `items_*`) — stats priced in gold 40, actives 40, costs 15, mana costs 12,
   enchantments 13, neutral 5: model vs judges ρ **0.217**. The worst gap: an unpriced sole NEW / DEL row (an active,
   a passive, a condition) was ±0.5 × type weight × `ITEM_ABILITY_F` — "Removed Chain Lightning ability" (Gleipnir
   7.38) −0.12, "Now also provides passive Behemoth's Blood" +0.12, both graded 4. Now × 2, × `NUMBERLESS_W` without a
   number, × `NICHE_W` for a niche target or a stacking limit ("Burn no longer does extra damage to illusions",
   "no longer stacks with other Kaya-based items"): ρ **0.217 → 0.424**; Gleipnir row −0.12 → −0.96. Priced stat
   rows (gold) are unchanged. Tried and not taken: item mana costs ×1.5–3 (calibrated better, ranked worse:
   0.425 → 0.415), `ITEM_ABILITY_F` 0.8–1.0 and `ITEM_GOLD_K` 6–8 (within ±0.01).
8. **Signal R refit** (`tools/fit_signal_r.py`, new): a Theil-Sen line, like the first fit (it reproduces its hero
   slope 0.131 ≈ 0.135 on the old nets), through the non-rework cells of the 24 patches. Heroes 0.135 × net + 0.095 →
   **0.15 × net − 0.019** (n 597, ρ 0.27); items 0.41 × net + 0.127 → **0.211 × net + 0.022** (n 219, ρ 0.35). The old
   drift came from the first 20 patches; on today's data an unchanged hero's pick share does not drift, so the old
   value pulled every hero rework ~0.7 toward a nerf. R never enters the cells it is fitted on, so one pass is final;
   run the tool after `build_site.py` whenever the weights or the adoption data change.

Effect of 6–8 (on top of 1–5): 480 cells move by more than 0.1 (375 hero, 105 item). Largest: Guardian Greaves 7.40
+0.64 → −1.50 (three aura effects lost), Gleipnir 7.38 −0.25 → −2.18, Gunpowder Gauntlet 7.38b +0.37 → +2.23,
Khanda 7.38 −1.84 → −3.33, Refresher Orb 7.41 +1.22 → 0.00 ("no longer refreshes items" −1.39), Treant Protector
7.40 +7.37 → +6.21. `corr(w, buff − nerf)` 0.811 → 0.783.

### 2026-11-11 (later) — outcome research, picks + bans, mana, old notes

Two research rounds checked the weights against what happened after each patch.
- Round 1: a 3-patch pilot on public ranked win rates.
- Round 2: the pro match database, 27 before/after windows from 7.35c, 1 012 changed hero cells with ≥ 20 games.

Findings:
- The direction of a cell is read well, and the size of one row adds almost nothing measurable.
- On a held-out patch, pick + ban share follows a plain "buff rows − nerf rows" count. Sign accuracy and explained
  variance for the count, the weights (without R), ridge on types and a pooled model on types:
  - count: 66.1 %, 5.6 %;
  - weights: 63.9 %, 4.2 %;
  - ridge: 61.6 %, 3.1 %;
  - pooled model: 64.3 %, 4.1 %.
- Going forward in time over 19 patches, the order is the same.
- Pro win rate and replay metrics (GPM, damage, lane) are 80–100 % sampling noise per cell, so they cannot fit type
  weights.
- So the type weights are not refit on outcomes. That needs the pro drafts of 2018–2023 (about 80 more patches).

What changed:

9. **Signal R for heroes reads picks + bans** (`tools/fetch_item_adoption.py hero_counts`). The count is the share of
   drafts that picked or banned the hero, where it used to be the player-games on it. A feared hero is banned, not
   picked. The refit moves heroes from 0.15 × net − 0.019 to **0.19 × net + 0.022, noise 0.41**: n 597 → 730, ρ
   0.27 → 0.30. Items are unchanged.
10. **Hero mana costs ×0.5 → ×0.35** (`MANA_COST_F`). In the pro data this is the one type the weights still
    over-rate. On the blind samples the new sample goes 0.471 → 0.506 and the old one 0.549 → 0.550; the class sits at
    0.64× of the anchors (judges 0.73×). ×0.25 and ×0.1 rank no better and under-rate it. "Mana Cost 25 → 0" now
    scores 1.86.
11. **Old notes without a verb get a direction** (`tools/patchgen/tags.py _guess_tag`). This affects the generator
    only, for the not-yet-annotated 7.06–7.20 patches. 251 rows read like "Cooldown from 40 to 15" or "Talent from +12
    Damage to +14", and 172 of them were MISC.
    - Parseable values now defer to `b()`, as with a verb.
    - Words or units between the numbers: the first value of each side decides.
    - Talents compare magnitudes, so "-3s Cooldown to -4s" is a bigger bonus.
    - "change from A to B" stays a swap.
    - 4 rows stay MISC.

Not changed: rows "from 0 to N" (6 on the site). They keep the numberless value (0.4–0.6). Counting them as +100 %,
like "from N to 0", would put "Base health regen 0 → 0.5" at ~2.6.

Effect of 9–10: 208 cells move by more than 0.1 (206 hero). Largest, mostly through R on reworks:
- Dragon Knight 7.38 −4.78 → −0.93;
- Doom 7.41 +2.55 → +5.48;
- Medusa 7.37 −2.47 → +0.06;
- Alchemist 7.38 −0.77 → −2.94.

Tried and not taken: **sentence embeddings** of the rows (BAAI/bge-small-en-v1.5, 19 190 hero rows):
- On pro drafts, held-out patch, the PCA-24 text directions do worse than the plain count:
  - with the count: sign 63.4 % against the count's 66.1 %;
  - with the types: sign 60.8 %.
- On the blind judges, trained on one sample and tested on the other:
  - embeddings alone: ρ 0.31, while the weights reach 0.51 / 0.55;
  - the weights plus embeddings: 0.516 / 0.569, against 0.506 / 0.550 for the weights alone. That is within the noise
    of 200 rows, so it does not justify a 130 MB model in the build.

Full research report: kept outside the repository.

### 2026-11-12 — the same check on 99 windows (pro drafts 2017–2023 added)

`tools/fetch_pro_drafts.py` reads the old Tier 1–2 leagues from Valve's Web API (260 league ids from Liquipedia
infoboxes, open qualifiers left out): 30 131 Captains Mode drafts with winners, 12.2017 – 2023, into
`.cache/pro_drafts.sqlite` (not in git). Other modes with bans (Captains Draft and the like) are not stored. With the
27 newer windows that is 99 before/after windows, 92 patches with a changed hero cell, 2 657 changed cells with ≥ 20
games (median 23 before, 24 after).

Result: four times the data, the same answer.
- Pick + ban share, held-out patch, sign accuracy and explained variance:
  - count "buff rows − nerf rows": 66.3 %, 7.6 %;
  - weights (without R): 64.6 %, 6.1 %;
  - ridge on types: 64.5 %, 5.4 %;
  - pooled model on types: 64.6 %, 6.0 %;
  - text directions (LSA): 64.8 %, 8.3 %.
- Training on earlier patches only (84 patches): count 66.2 %, 7.1 %; weights 64.4 %, 5.8 %; ridge 63.8 %, 4.7 %.
- Pro win rate is still 95 % sampling noise per cell; nothing predicts it beyond 56 % sign.
- Type multipliers fitted on the data (pooled, λ 30) agree with earlier cuts: stats ×0.34, mana costs ×0.32, damage
  ×0.58, cooldown ×0.60; BKB-piercing, projectile speed, lifesteal ×2–3. The model that uses them does not beat the
  current weights on a held-out patch, so no type weight is changed from them.

So: the direction of a change predicts what pros do next; its size, as any of these models reads it, does not add a
measurable amount. The weights stay as they are; the ranking of heroes by size within one direction is weak evidence.

### Accuracy of the row weights, in plain numbers (2026-11-12)

Share of row pairs that the weights order the same way as the blind judges (pairs the judges grade alike are skipped;
`pairwise.py`, kept outside the repository):

| Sample | Before the audit (11-10) | Now | Two judges with each other |
|---|---|---|---|
| New, 200 rows, mean of two judges | 60.9 % | 73.2 % | 82.7 % |
| Same, judges 1+ grade apart | 64.9 % | 80.5 % | |
| Same, judges 2+ grades apart | | 94.3 % | |
| Old, 112 rows, one judge | 73.3 % | 78.1 % | |

The new sample was used to choose the fixes, so its gain is partly fitted. The old sample was not, and it gained
4.8 points.

## Hero rows by Valve's own steps (2026-12-27)

Owner: weigh the changes by their numbers and words over all patches, not by how pros play. A hero's buff / nerf / new /
removed row (`patch/hero_row_size.py`) no longer uses signal J, the type weight, the ultimate x1.3 or the skill priority:

`size = 0.68 x (type x place x (0.62 + 0.76 x share)) ^ 1.5`

- **share**: the part of all Valve's steps of that type and place since 7.08 that were smaller
  (`data/rules/step_history.json`, 120 datafeeds, `tools/build_step_history.py`). "By N" base stats use the absolute step.
- **type** 0.75 (mana cost) to 1.25 (charges); **place**: ability 1.1, innate 1.05, facet 1, base stat 0.95, shard 0.9,
  scepter 0.85, talent 0.55. Set from the two blind judges' mean grades of 3 752 numbered rows.
- **a row without a number** is an ordinary row (1.0): looks and tooltips 0.1, controls 0.5, niche targets 0.7. All 2 526
  distinct notes of this kind (7.06d-7.41e) were read to write the groups.

Why no weights per era: the usual step per type barely moved in nine years (damage 13-17 %, cooldown 12-15 %, mana cost
11-14 %).

**Check**: the shift of the pros' pick + ban share after 92 patches, 2 657 hero cells. The sizes are not fitted on it, but this
variant was chosen on it out of about ten.

| sizes | Spearman rho | explained |
|---|---|---|
| before | 0.271 | 6.1 % |
| **now** | **0.290** (gain 95 % +0.007 ... +0.030) | 7.2 % |
| the same with power 1 instead of 1.5 (flatter) | 0.295 | 7.6 % |
| numberless rows x1.3-2.5, as the judges grade them | 0.287 | 6.9 % |
| buffs minus nerfs, no sizes | 0.290 | 7.4 % |

Better in each of the four eras (7.08-7.22, 7.23-7.29, 7.30-7.35, 7.36-7.42). Limits: a plain count predicts the pros as well, so
the sizes are for reading a patch, not a measurement to the second decimal. Items keep the gold scale, units the old formula;
swaps and reworks keep signals K and R. R was refitted for heroes: slope 0.19 -> 0.235; its drift stays 0.022
(the fit gives 0.05, 95 % by patch -0.04 ... +0.12: no different).
