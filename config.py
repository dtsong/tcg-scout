"""Rotation Scout configuration constants."""

# Regulation marks that survive rotation (H = Temporal Forces onward)
ROTATION_LEGAL_REGULATION_MARKS = {"H", "I"}

# Fallback: explicit set codes if regulation marks are inconsistent
# SV5+ (Temporal Forces onward, including JP-only sets)
ROTATION_LEGAL_SETS = {
    # International sets
    "sv5",
    "sv5a",
    "sv6",
    "sv6a",
    "sv7",
    "sv7a",
    "sv8",
    "sv8a",
    # JP Mega Evolution sets
    "me01",
    "me02",
    "me02.5",
    "me03",
    "me04",
    "me05",
    "me06",
    # Promos
    "svp",
}

# --- Format registry ---
FORMATS = {
    "nihil-zero": {
        "name": "Nihil Zero",
        "name_en": "Perfect Order",
        "dataset_start": "2026-01-23",
        "dataset_end": "2026-03-13",
        "rotation_date": "2026-04-10",
        "description": "Temporal Forces through Mega Evolution: Perfect Order",
        "db_name": "scout.db",
        "region": "jp",
    },
    "ninja-spinner": {
        "name": "Ninja Spinner",
        "name_en": "Chaos Rising",
        "dataset_start": "2026-03-14",
        "dataset_end": "2026-06-04",
        "rotation_date": "2026-06-05",
        "description": "Temporal Forces through Mega Evolution: Chaos Rising",
        "db_name": "ninja-spinner.db",
        "region": "jp",
    },
    "abyss-eye": {
        "name": "Abyss Eye",
        "name_en": "Abyss Eye",
        "dataset_start": "2026-06-05",
        "dataset_end": "2026-08-13",
        "rotation_date": "2026-08-14",
        "description": "Temporal Forces through Mega Evolution: Abyss Eye",
        "db_name": "abyss-eye.db",
        "region": "jp",
    },
    # JP format windows follow JP_SET_RELEASES (below); tests/test_release_schedule.py
    # pins each window to its set's legal date (release + 14 days).
    # Storm Emeralda (M6) covers City League 2027 Season 1 and CL 2027 Yokohama/Chiba.
    "storm-emeralda": {
        "name": "Storm Emeralda",
        "name_en": "Storm Emerald",
        "dataset_start": "2026-08-14",
        "dataset_end": "2026-12-10",
        "rotation_date": "2026-12-11",
        "description": "Temporal Forces through Mega Evolution: Storm Emeralda",
        "db_name": "storm-emeralda.db",
        "region": "jp",
    },
    # Hadou Seeker (M7, "Aura Seeker" in PokeBeach's translation; cards reach
    # English in Flowing Fists, 2027-02-06). dataset_end assumes the ex-star triple
    # sets (2027-05-21) are the next format boundary; see JP_SET_RELEASES.
    "hadou-seeker": {
        "name": "Hadou Seeker",
        "name_en": "Flowing Fists",
        "dataset_start": "2026-12-11",
        "dataset_end": "2027-06-03",
        "rotation_date": "2027-06-04",
        "description": "Temporal Forces through Mega Evolution: Hadou Seeker",
        "db_name": "hadou-seeker.db",
        "region": "jp",
    },
    # TPCi (English) Standard — international Regionals, ICs, Worlds, and grassroots
    # majors aggregated from limitlesstcg.com. Cardpool spans Temporal Forces (TEF)
    # through Perfect Order (POR) — the post-2025-09 rotation window.
    "tpci-standard": {
        "name": "TPCi Standard 2025-26",
        "name_en": "Temporal Forces - Perfect Order",
        "dataset_start": "2025-09-12",
        "dataset_end": "2026-09-04",
        "rotation_date": "2026-09-05",
        "description": "International Standard (Regionals, ICs, Worlds, grassroots majors)",
        "db_name": "tpci-standard.db",
        "region": "tpci",
    },
    # TPCi 2026-27 season. Opens the week after Worlds 2026 (2026-08-28, San
    # Francisco). The next Standard rotation has not been announced; dataset_end
    # is a placeholder that must be tightened once TPCi publishes the 2027 date.
    "tpci-standard-2027": {
        "name": "TPCi Standard 2026-27",
        "name_en": "2026-27 Standard (regulation H-I-J)",
        "dataset_start": "2026-09-05",
        "dataset_end": "2027-09-03",
        "rotation_date": "2027-09-04",
        "description": "International Standard, 2026-27 season (Regionals, ICs, Worlds, grassroots majors)",
        "db_name": "tpci-standard-2027.db",
        "region": "tpci",
    },
    # Historical international Standard — the 2025 spring rotation (regulation
    # marks F removed, G+H legal), spanning the post-Journey Together cardpool up
    # to the eve of Mega Evolution. Bracket events: NAIC 2025, Worlds 2025.
    # Spike for the historical multi-format backfill; bounded by --until so it
    # does not bleed into tpci-standard (2025-09-12+).
    "tpci-standard-2025": {
        "name": "TPCi Standard Spring 2025",
        "name_en": "2025 Standard (post-F rotation)",
        "dataset_start": "2025-04-11",
        "dataset_end": "2025-09-11",
        "rotation_date": "2025-09-12",
        "description": "International Standard, 2025 spring rotation (regulation G-H): "
        "NAIC 2025, Worlds 2025, and majors before Mega Evolution",
        "db_name": "tpci-standard-2025.db",
        "region": "tpci",
    },
    # Historical international Standard — the 2024-25 season (regulation marks
    # F-G-H legal, post-E rotation), spanning NAIC 2024, Worlds 2024, and the
    # 2024-25 Regional/IC circuit. Pre-Labs majors (Worlds/NAIC/EUIC 2024) are
    # ingested via the main-site standings fallback. Bounded by --until so it
    # does not bleed into tpci-standard-2025 (2025-04-11+).
    "tpci-standard-2024": {
        "name": "TPCi Standard 2024-25",
        "name_en": "2024-25 Standard (post-E rotation)",
        "dataset_start": "2024-04-05",
        "dataset_end": "2025-04-10",
        "rotation_date": "2025-04-11",
        "description": "International Standard, 2024-25 season (regulation F-G-H): "
        "NAIC 2024, Worlds 2024, and the 2024-25 Regional/IC circuit",
        "db_name": "tpci-standard-2024.db",
        "region": "tpci",
    },
}

DEFAULT_FORMAT = "storm-emeralda"


def format_region(format_slug: str) -> str:
    """Return "jp" or "tpci": which scrapers and backfills apply to a format."""
    return get_format_config(format_slug)["region"]


def get_format_config(format_slug: str) -> dict:
    """Get configuration for a format by slug. Raises KeyError if not found."""
    if format_slug not in FORMATS:
        raise KeyError(f"Unknown format: {format_slug!r}. Available: {list(FORMATS.keys())}")
    return FORMATS[format_slug]


def is_format_frozen(format_slug: str, today: str | None = None) -> bool:
    """True once a format's dataset window has closed.

    A frozen format can never gain placements, so its exported JSON is
    byte-stable and does not need recomputing on every pipeline run.
    """
    from datetime import date

    today = today or date.today().isoformat()
    return get_format_config(format_slug)["dataset_end"] < today


# --- JP release schedule ---
# Curated by hand: the official product list renders client-side and news sites
# block scripted fetches, and the schedule changes a few times a year.
# ``starts_format`` marks releases that open a new JP format window (main
# expansions). High Class Packs, special sets and decks add cards but do not
# split the data. ``format`` links the release to its config.FORMATS slug, or is
# None until that format is added. `scout release-check` fails the daily scrape
# once a format-starting set is legal without a format.
JP_LEGALITY_DELAY_DAYS = 14
JP_RELEASE_WARNING_DAYS = 21
_POKEBEACH_M7 = "https://www.pokebeach.com/2026/11/aura-seeker-all-78-main-set-cards-revealed"

JP_SET_RELEASES: tuple[dict, ...] = (
    {
        "code": "M6",
        "name": "Storm Emeralda",
        "kind": "expansion",
        "release_date": "2026-07-31",
        "starts_format": True,
        "format": "storm-emeralda",
        "source": "https://www.pokemon-card.com/products/",
    },
    {
        "code": "M7",
        "name": "Hadou Seeker",
        "kind": "expansion",
        "release_date": "2026-11-27",
        "starts_format": True,
        "format": "hadou-seeker",
        "source": "https://www.pokemon-card.com/ex/m7/",
    },
    {
        # PokeBeach lists "February 29th", which does not exist in 2027.
        # Unconfirmed until the official date is announced.
        "code": None,
        "name": "MEGA x MEGA Parade",
        "kind": "high-class",
        "release_date": None,
        "starts_format": False,
        "format": None,
        "source": _POKEBEACH_M7,
    },
    {
        "code": None,
        "name": "MEGA Attack Special Set",
        "kind": "special",
        "release_date": "2027-03-19",
        "starts_format": False,
        "format": None,
        "source": _POKEBEACH_M7,
    },
    {
        # First Pokemon ex-star series sets (Entei, Suicune, Raikou).
        "code": None,
        "name": "Magma Heartbeat / Aurora Ripples / Lightning Impact",
        "kind": "expansion",
        "release_date": "2027-05-21",
        "starts_format": True,
        "format": None,
        "source": _POKEBEACH_M7,
    },
    {
        "code": None,
        "name": "ex-star Battle Start Decks",
        "kind": "deck",
        "release_date": "2027-05-21",
        "starts_format": False,
        "format": None,
        "source": _POKEBEACH_M7,
    },
)


def jp_legal_date(release_date: str) -> str:
    """JP sets are tournament-legal two weeks after release."""
    from datetime import date, timedelta

    legal = date.fromisoformat(release_date) + timedelta(days=JP_LEGALITY_DELAY_DAYS)
    return legal.isoformat()


def check_jp_release_coverage(today: str | None = None) -> tuple[list[str], list[str]]:
    """Return (errors, warnings) about gaps between the schedule and config.FORMATS.

    Errors mean the daily scrape would silently collect nothing (no JP format
    is active, or a legal set has no format). Warnings give three weeks' notice.
    """
    from datetime import date, timedelta

    today_d = date.fromisoformat(today) if today else date.today()
    today_s = today_d.isoformat()
    errors: list[str] = []
    warnings: list[str] = []

    jp = {slug: f for slug, f in FORMATS.items() if f["region"] == "jp"}
    starts = {f["dataset_start"] for f in jp.values()}
    active = [s for s, f in jp.items() if f["dataset_start"] <= today_s <= f["dataset_end"]]
    if not active:
        errors.append(
            f"no active JP format on {today_s}: add the next set to "
            "config.FORMATS and JP_SET_RELEASES"
        )
    for slug in active:
        end = date.fromisoformat(jp[slug]["dataset_end"])
        days_left = (end - today_d).days
        if (
            days_left <= JP_RELEASE_WARNING_DAYS
            and (end + timedelta(days=1)).isoformat() not in starts
        ):
            warnings.append(f"{slug} ends on {end} ({days_left} days) and no JP format follows it")

    for release in JP_SET_RELEASES:
        if not release["starts_format"] or release["format"]:
            continue
        legal = date.fromisoformat(jp_legal_date(release["release_date"]))
        days = (legal - today_d).days
        if days <= 0:
            errors.append(f"{release['name']} has been legal since {legal} but has no JP format")
        elif days <= JP_RELEASE_WARNING_DAYS:
            warnings.append(
                f"{release['name']} becomes legal on {legal} ({days} days); "
                "add its format to config.FORMATS"
            )
    return errors, warnings


def get_formats_by_status(frozen: bool, today: str | None = None) -> list[str]:
    """Format slugs partitioned by whether their dataset window has closed."""
    return [slug for slug in FORMATS if is_format_frozen(slug, today) is frozen]


# Dataset window — JP City League results (backward compat, delegates to default format)
DATASET_START = FORMATS[DEFAULT_FORMAT]["dataset_start"]
DATASET_END = FORMATS[DEFAULT_FORMAT]["dataset_end"]
ROTATION_DATE = FORMATS[DEFAULT_FORMAT]["rotation_date"]

# Tier thresholds (meta share percentage)
TIER_THRESHOLDS = {
    "S": 15.0,
    "A": 8.0,
    "B": 3.0,
    "C": 1.0,
    # Below C = Rogue
}

# Tier weights for buy list priority scoring
TIER_WEIGHTS = {
    "S": 5,
    "A": 3,
    "B": 1,
    "C": 0,
    "Rogue": 0,
}

# Placement weights for performance-weighted tier scoring (City League, 64-player)
PLACEMENT_WEIGHTS = {
    1: 3.0,
    2: 2.5,
    3: 2.0,
    4: 2.0,
    5: 1.5,
    6: 1.5,
    7: 1.5,
    8: 1.5,
    9: 1.2,
    10: 1.2,
    11: 1.2,
    12: 1.2,
    13: 1.2,
    14: 1.2,
    15: 1.2,
    16: 1.2,
}
# Default weight for standings beyond top 16
PLACEMENT_WEIGHT_DEFAULT = 1.0

# Breakout score thresholds for Rogue Spotlight
BREAKOUT_THRESHOLD = 50  # Minimum score (0-100) to qualify for Rogue Spotlight
BREAKOUT_DISPLAY_COUNT = 3  # Max rogues shown in spotlight

# Minimum adoption percentage change (week-over-week) to classify as rising/falling.
TECH_TREND_THRESHOLD = 2.0

# Tech/meta cards tracked in the Weather Forecast.
# Non-archetype-defining cards whose adoption rates signal meta shifts.
TECH_CARD_WATCHLIST = {
    # Draw / search
    "Ultra Ball",
    "Buddy-Buddy Poffin",
    "Rare Candy",
    "Night Stretcher",
    "Pokégear 3.0",
    "Bug Catching Set",
    # Supporters
    "Boss's Orders",
    "Judge",
    "Crispin",
    "Lillie's Determination",
    "Dawn",
    "Cyrano",
    "Briar",
    "Hilda",
    "Lana's Aid",
    "Brock's Scouting",
    "Rosa's Encouragement",
    "Team Rocket's Petrel",
    "Ciphermaniac's Codebreaking",
    # Tools / Items
    "Poké Pad",
    "Energy Switch",
    "Switch",
    "Air Balloon",
    "Fighting Gong",
    # Stadiums
    "Jamming Tower",
    "Team Rocket's Watchtower",
    "Area Zero Underdepths",
    "Risky Ruins",
    "Battle Cage",
    # Energy
    "Unfair Stamp",  # ACE SPEC
    "Legacy Energy",  # ACE SPEC
    "Neo Upper Energy",  # ACE SPEC
    "Prime Catcher",  # ACE SPEC
    "Mist Energy",
    # Tech Pokemon
    "Shaymin",
    "Munkidori",
    "Solrock",
    "Lunatone",
    "Fezandipiti ex",
}

# Champions League weighting multiplier (7000-player field)
CL_WEIGHT_MULTIPLIER = {
    "masters": 5.0,
    "seniors": 2.0,
    "juniors": 2.0,
}

# Limitless tournament URLs for Champions League events
CL_TOURNAMENT_IDS = {
    "https://limitlesstcg.com/tournaments/547",  # Fukuoka CL 2026
    "https://limitlesstcg.com/tournaments/548",  # Osaka CL 2026
}

# CL boost factor for Optimal 60 computation
CL_BOOST_FACTOR = CL_WEIGHT_MULTIPLIER["masters"]  # 5.0

# Core card thresholds
CORE_INCLUSION_RATE = 0.75
CORE_AVG_COPIES_POKEMON = 3
CORE_AVG_COPIES_OTHER = 2  # Trainers and Energy

# Scraping — JP City League (limitlesstcg.com)
LIMITLESS_BASE_URL = "https://limitlesstcg.com"
LIMITLESS_REQUESTS_PER_MINUTE = 25
LIMITLESS_TIMEOUT = 30.0
LIMITLESS_MAX_RETRIES = 3

# Scraping — Labs Limitless (international tournament data)
LABS_BASE_URL = "https://limitlesstcg.com"  # Main site for metadata + decklists; Labs standings use labs.limitlesstcg.com
LABS_REQUESTS_PER_MINUTE = 20
LABS_TIMEOUT = 30.0
LABS_MAX_RETRIES = 3

# Country codes run by The Pokemon Company (TPC) on circuits separate from the
# international TPCi Play! Pokemon program (Regionals/ICs/Worlds). Their events
# (e.g. JP Champions League, Korean League) surface on the same Limitless listing
# but belong to different formats/cardpools, so the TPCi scrape excludes them by
# country even when Labs standings exist for them.
TPC_REGION_COUNTRIES = frozenset({"JP", "KR"})

# Labs matchup analysis thresholds
LABS_MIN_MATCHES_TO_PUBLISH = 30  # Minimum H2H matches to publish a pair win rate
LABS_MIN_MATCHES_CONFIDENT = (
    80  # H2H matches above which a pair is "confident" (vs tentative 30-79)
)
LABS_MIN_ENCOUNTERS_TO_PUBLISH = 5  # Minimum weighted encounters for record-based fallback
LABS_CI_Z = 1.96  # z-score for 95% confidence interval (used in Wilson and Wald CIs)

# Pokemon JP API: event_type[] codes listed by scrape-jp, one request per code.
# Observed 2026-11-25: 3:1 = Champions League / championship tier, 3:2 = City League,
# 3:7 = casual store events; 3:3-3:6 return 404 (no events); 3:8 returns HTTP 400
# (retired). PokemonJPAPIClient skips a rejected code instead of failing the scrape.
POKEMON_JP_CITY_LEAGUE_EVENT_TYPES = [
    "3:1",
    "3:2",
    "3:3",
    "3:4",
    "3:5",
    "3:6",
    "3:7",
]

# Pokemon JP API: how far official results may trail Limitless (which lists the
# same City Leagues) before a Cloudflare-blocked scrape-jp run fails instead of
# being skipped. Short blocks are routine on CI runner IPs and self-heal on the
# next run; a week of missing official results means the block is not transient.
JP_API_BLOCK_TOLERANCE_DAYS = 7

# Pokemon JP API: Champions League event_holding_ids
# Discovered via /event_result_detail_search probing and /event/result/list page
POKEMON_JP_CL_EVENTS = {
    "yokohama-2026": {
        "name": "Champions League 2026 Yokohama",
        "date": "2025-09-21",
        "events": {
            795984: "masters",
            795978: "seniors",  # Day 1
            795979: "seniors",  # Day 2
            795981: "juniors",  # Day 1
            795982: "juniors",  # Day 2
        },
    },
    "aichi-2026": {
        "name": "Champions League 2026 Aichi",
        "date": "2025-12-07",
        "events": {
            849967: "masters",
            849961: "seniors",  # Day 1
            849962: "seniors",  # Day 2
            849964: "juniors",  # Day 1
            849965: "juniors",  # Day 2
        },
    },
    "fukuoka-2026": {
        "name": "Champions League 2026 Fukuoka",
        "date": "2026-02-23",
        "events": {
            903703: "masters",
            903701: "seniors",
            903702: "juniors",
        },
    },
    "osaka-2026": {
        "name": "Champions League 2026 Osaka",
        "date": "2026-03-29",
        "events": {
            981570: "masters",
            953305: "seniors",  # Day 1
            953306: "seniors",  # Day 2
            953308: "juniors",  # Day 1
            953309: "juniors",  # Day 2
        },
    },
}

# TCGdex
TCGDEX_API_URL = "https://api.tcgdex.net/v2/en"

# Anchor cards for content-based archetype classification.
# Primary anchor -> secondary anchor -> archetype name.
# If primary matches but no secondary does, uses "_default".
ARCHETYPE_ANCHOR_CARDS: dict[str, dict[str, str] | str] = {
    # --- Mega Greninja (must precede Dragapult ex — Greninja line is primary attacker) ---
    "Mega Greninja ex": {
        "_default": "Greninja-Mega",
        "Dragapult ex": "Dragapult / Greninja-Mega",
        "Dudunsparce": "Dudunsparce / Greninja-Mega",
        "Dusknoir": "Dusknoir / Greninja-Mega",
        "Mega Starmie ex": "Greninja-Mega / Starmie-Mega",
        "Noctowl": "Greninja-Mega / Noctowl",
        "Mega Kangaskhan ex": "Greninja-Mega / Kangaskhan-Mega",
        "Munkidori": "Greninja-Mega / Munkidori",
    },
    # --- Standard archetypes ---
    "Charizard ex": {
        "_default": "Charizard",
        "Pidgeot ex": "Charizard / Pidgeot",
        "Dusknoir": "Charizard / Dusknoir",
    },
    "Dragapult ex": {
        "_default": "Dragapult",
        "Pidgeot ex": "Dragapult / Pidgeot",
        "Dusknoir": "Dragapult / Dusknoir",
        "Noctowl": "Dragapult / Noctowl",
        "Blaziken ex": "Blaziken / Dragapult",
        "Typhlosion": "Dragapult / Typhlosion",
    },
    "Gardevoir ex": "Gardevoir",
    "Raging Bolt ex": "Ogerpon / Raging-Bolt",
    "Gholdengo ex": "Gholdengo",
    "Terapagos ex": "Terapagos",
    "Archaludon ex": "Archaludon",
    "Miraidon ex": "Miraidon",
    "Grimmsnarl ex": {
        "_default": "Grimmsnarl",
        "Munkidori": "Grimmsnarl / Munkidori",
    },
    "Froslass ex": {
        "_default": "Froslass",
        "Munkidori": "Froslass / Munkidori",
        "Grimmsnarl ex": "Froslass / Grimmsnarl",
        "Grimmsnarl": "Froslass / Grimmsnarl",
    },
    "Alakazam ex": {
        "_default": "Alakazam",
        "Dudunsparce": "Alakazam / Dudunsparce",
    },
    # --- Mega Evolution archetypes (CL card names include "Mega" prefix) ---
    "Mega Froslass ex": {
        "_default": "Froslass-Mega",
        "Grimmsnarl ex": "Froslass-Mega / Grimmsnarl",
        "Marnie's Grimmsnarl ex": "Froslass-Mega / Grimmsnarl",
        "Grimmsnarl": "Froslass-Mega / Grimmsnarl",
    },
    "Mega Absol ex": {
        "_default": "Absol-Mega",
        "Mega Kangaskhan ex": "Absol-Mega / Kangaskhan-Mega",
    },
    "Mega Kangaskhan ex": {
        "_default": "Kangaskhan-Mega",
        "Latias ex": "Kangaskhan-Mega / Latias",
        "Teal Mask Ogerpon ex": "Kangaskhan-Mega / Ogerpon",
    },
    "Mega Lucario ex": {
        "_default": "Lucario-Mega",
        "Solrock": "Lucario-Mega / Solrock",
        "Hariyama": "Hariyama / Lucario-Mega",
    },
    "Mega Starmie ex": {
        "_default": "Starmie-Mega",
        "Greninja ex": "Greninja / Starmie-Mega",
        "Dusknoir": "Dusknoir / Starmie-Mega",
    },
    "Mega Venusaur ex": {
        "_default": "Venusaur-Mega",
        "Ogerpon ex": "Ogerpon / Venusaur-Mega",
    },
    "Mega Slowbro ex": "Slowbro-Mega",
    "Mega Skarmory ex": "Skarmory-Mega",
    # --- Trainer-owned Pokemon (CL uses "Trainer's Pokemon" naming) ---
    "Marnie's Grimmsnarl ex": {
        "_default": "Grimmsnarl",
        "Munkidori": "Grimmsnarl / Munkidori",
        "Froslass": "Froslass / Grimmsnarl",
    },
    "Cynthia's Garchomp ex": {
        "_default": "Garchomp / Roserade",
        "Cynthia's Roserade": "Garchomp / Roserade",
    },
    # --- Team Rocket archetypes ---
    "Team Rocket's Mewtwo ex": {
        "_default": "Mewtwo / Spidops",
        "Team Rocket's Spidops": "Mewtwo / Spidops",
    },
    "Team Rocket's Honchkrow": {
        "_default": "Honchkrow / Porygon-Z",
    },
    "N's Zoroark ex": {
        "_default": "Darmanitan / Zoroark",
        "N's Darmanitan": "Darmanitan / Zoroark",
    },
    # --- Non-ex variants (CL decklists may use non-ex forms) ---
    "Flareon ex": {
        "_default": "Flareon",
        "Noctowl": "Flareon / Noctowl",
    },
    "Empoleon ex": {
        "_default": "Empoleon",
        "Steven's Metagross ex": "Empoleon / Metagross",
    },
    "Alakazam": {
        "_default": "Alakazam",
        "Dudunsparce": "Alakazam / Dudunsparce",
    },
    "Froslass": {
        "_default": "Froslass",
        "Munkidori": "Froslass / Munkidori",
        "Grimmsnarl ex": "Froslass / Grimmsnarl",
        "Marnie's Grimmsnarl ex": "Froslass / Grimmsnarl",
        "Grimmsnarl": "Froslass / Grimmsnarl",
    },
    "Zoroark": "Zoroark",
    # --- Support/rogue archetypes ---
    "Dipplin": {
        "_default": "Dipplin / Thwackey",
        "Thwackey": "Dipplin / Thwackey",
        "Rillaboom": "Dipplin / Rillaboom",
    },
    "Arboliva ex": {
        "_default": "Arboliva",
        "Meganium": "Arboliva / Meganium",
        "Beedrill ex": "Arboliva / Beedrill",
    },
    "Crustle": "Crustle",
    "Dwebble": "Crustle",
    # --- Ninja Spinner format anchors ---
    "Ceruledge ex": {
        "_default": "Ceruledge",
        "Solrock": "Ceruledge / Solrock",
    },
    "Barbaracle": "Barbaracle / Okidogi",
    "Mega Diancie ex": {
        "_default": "Diancie-Mega",
        "Dusknoir": "Diancie-Mega / Dusknoir",
        "Mega Slowbro ex": "Diancie-Mega / Slowbro-Mega",
    },
    "Jellicent ex": "Jellicent",
    "Cornerstone Mask Ogerpon ex": "Ogerpon-Cornerstone",
    "Teal Mask Ogerpon ex": {
        "_default": "Ogerpon-Teal",
        "Hydrapple ex": "Hydrapple / Ogerpon-Teal",
    },
    "Slowking": "Slowking",
    "Hop's Zacian ex": "Hop's Zacian ex",
    "Mega Sharpedo ex": "Sharpedo-Mega",
    "Mega Lopunny ex": "Lopunny-Mega",
    "Mega Yanmega ex": "Yanmega-Mega",
    "Mega Gardevoir ex": "Gardevoir-Mega",
    "Mega Mawile ex": "Mawile-Mega",
    "Mega Heracross ex": "Heracross-Mega",
    "Mega Gengar ex": "Gengar-Mega",
    "Mega Dragalge ex": "Dragalge-Mega",
    "Mega Clefable ex": "Clefable-Mega",
    "Mega Meganium ex": "Meganium-Mega",
    "Ethan's Typhlosion": "Ethan's Typhlosion",
    "Genesect ex": {
        "_default": "Genesect",
        "Metagross": "Genesect / Metagross",
    },
    "Decidueye ex": "Decidueye",
    "Pikachu ex": "Pikachu",
    "Aegislash": "Aegislash",
    "Regigigas": "Regigigas",
    "Hydrapple ex": "Hydrapple",
    "Leafeon ex": "Leafeon",
    "Flygon ex": "Flygon",
    "Cinccino ex": "Cinccino",
    "Gourgeist ex": "Gourgeist",
    "Farigiraf ex": "Farigiraf",
    "Hydreigon ex": "Hydreigon",
    "Reshiram ex": "Reshiram",
    "Misty's Gyarados": "Misty's Gyarados",
    # --- Abyss Eye (M5) format anchors ---
    "Lurantis ex": "Lurantis",
    "Wailord ex": "Wailord",
    "Rampardos ex": "Rampardos",
    "Morpeko ex": "Morpeko",
    "Mega Zeraora ex": "Zeraora-Mega",
    "Mega Chandelure ex": "Chandelure-Mega",
    "Mega Darkrai ex": "Darkrai-Mega",
    "Mega Excadrill ex": "Excadrill-Mega",
}

# JP card name -> EN card name mapping for classifying JP City League decklists.
# Only includes names that appear in ARCHETYPE_ANCHOR_CARDS (primary + secondary).
JP_CARD_NAME_MAP: dict[str, str] = {
    # --- Primary anchor cards (ex Pokemon) ---
    "リザードンex": "Charizard ex",
    "ドラパルトex": "Dragapult ex",
    "タケルライコex": "Raging Bolt ex",
    "テラパゴスex": "Terapagos ex",
    "ブリジュラスex": "Archaludon ex",
    "ミライドンex": "Miraidon ex",
    "サーナイトex": "Gardevoir ex",
    "サーフゴーex": "Gholdengo ex",
    "ブースターex": "Flareon ex",
    "ソウブレイズex": "Ceruledge ex",
    "エンペルトex": "Empoleon ex",
    "オリーヴァex": "Arboliva ex",
    "バシャーモex": "Blaziken ex",
    # Mega anchors
    "メガユキメノコex": "Mega Froslass ex",
    "メガアブソルex": "Mega Absol ex",
    "メガガルーラex": "Mega Kangaskhan ex",
    "メガルカリオex": "Mega Lucario ex",
    "メガゲッコウガex": "Mega Greninja ex",
    "メガスターミーex": "Mega Starmie ex",
    "メガフシギバナex": "Mega Venusaur ex",
    "メガヤドランex": "Mega Slowbro ex",
    "メガエアームドex": "Mega Skarmory ex",
    "メガミミロップex": "Mega Lopunny ex",
    "メガサーナイトex": "Mega Gardevoir ex",
    "メガサメハダーex": "Mega Sharpedo ex",
    "メガディアンシーex": "Mega Diancie ex",
    "メガメガニウムex": "Mega Meganium ex",
    # Trainer-owned anchors
    "マリィのオーロンゲex": "Marnie's Grimmsnarl ex",
    "シロナのガブリアスex": "Cynthia's Garchomp ex",
    "ロケット団のミュウツーex": "Team Rocket's Mewtwo ex",
    "ダイゴのメタグロスex": "Steven's Metagross ex",
    "ロケット団のドンカラス": "Team Rocket's Honchkrow",
    "Nのゾロアークex": "N's Zoroark ex",
    "Nのヒヒダルマ": "N's Darmanitan",
    # Ninja Spinner format anchors
    "モモワロウex": "Pecharunt ex",
    "ブルンゲルex": "Jellicent ex",
    "カジッチュ": "Dipplin",
    "メガヤンマex": "Mega Yanmega ex",
    "メガクチートex": "Mega Mawile ex",
    "メガヘラクロスex": "Mega Heracross ex",
    "メガゲンガーex": "Mega Gengar ex",
    "カミッチュex": "Hydrapple ex",
    "リーフィアex": "Leafeon ex",
    "ホップのザシアンex": "Hop's Zacian ex",
    "カプ・コケコex": "Tapu Koko ex",
    "ピカチュウex": "Pikachu ex",
    "ゲノセクトex": "Genesect ex",
    "ヤドキング": "Slowking",
    "キチキギスex": "Fezandipiti ex",
    "スピアーex": "Beedrill ex",
    "ラティアスex": "Latias ex",
    "オーガポン いしずえのめんex": "Cornerstone Mask Ogerpon ex",
    "イツキのバクフーン": "Ethan's Typhlosion",
    "ジュナイパーex": "Decidueye ex",
    "ドラミドロex": "Mega Dragalge ex",
    "ピッピex": "Mega Clefable ex",
    "チンチラex": "Cinccino ex",
    "カボチャex": "Gourgeist ex",
    "レシラムex": "Reshiram ex",
    "カスミのギャラドス": "Misty's Gyarados",
    # Abyss Eye (M5) anchors
    "ラランテスex": "Lurantis ex",
    "ホエルオーex": "Wailord ex",
    "ラムパルドex": "Rampardos ex",
    "モルペコex": "Morpeko ex",
    "メガゼラオラex": "Mega Zeraora ex",
    "メガシャンデラex": "Mega Chandelure ex",
    "メガダークライex": "Mega Darkrai ex",
    "メガドリュウズex": "Mega Excadrill ex",
    # --- Secondary cards (non-ex, used in composite detection) ---
    "ヨノワール": "Dusknoir",
    "ヨルノズク": "Noctowl",
    "ピジョットex": "Pidgeot ex",  # Not in Ninja Spinner; only Nihil Zero
    "ノココッチ": "Dudunsparce",
    "マシマシラ": "Munkidori",
    "ソルロック": "Solrock",
    "ハリテヤマ": "Hariyama",
    "ゲッコウガex": "Greninja ex",
    "オーガポン みどりのめんex": "Teal Mask Ogerpon ex",
    "シロナのロズレイド": "Cynthia's Roserade",
    "ロケット団のワナイダー": "Team Rocket's Spidops",
    "ロケット団のポリゴンZ": "Porygon-Z",
    "メガニウム": "Meganium",
    "バチンキー": "Thwackey",
    "ゴリランダー": "Rillaboom",
    "メタグロス": "Metagross",
    "カメテテ": "Binacle",
    "ガメノデス": "Barbaracle",
    # Non-ex anchor variants
    "ユキメノコ": "Froslass",
    "ユキメノコex": "Froslass ex",
    "オーロンゲ": "Grimmsnarl",
    "オーロンゲex": "Grimmsnarl ex",
    "ゾロアーク": "Zoroark",
    "フーディン": "Alakazam",
    "フーディンex": "Alakazam ex",
    "イワパレス": "Crustle",
    "イシズマイ": "Dwebble",
}

# LLM configuration for auto-generated reports
REPORT_LLM_MODEL = "claude-haiku-4-5-20251001"
REPORT_LLM_TEMPERATURE = 0.3
REPORT_LLM_MAX_TOKENS = 2048
