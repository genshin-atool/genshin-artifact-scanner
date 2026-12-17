import json
import math

from .. import artifact
from ..log import Log
from .stats import MAIN_STAT_KINDS, SUB_STAT_KINDS, main_stat_value

_FORMAT = "GOOD"
_SOURCE = "Genshin ATool"
_VERSION = 3

_SLOT_KEYS = {
    artifact.ArtifactPiece.FLOWER: "flower",
    artifact.ArtifactPiece.PLUME: "plume",
    artifact.ArtifactPiece.SANDS: "sands",
    artifact.ArtifactPiece.GOBLET: "goblet",
    artifact.ArtifactPiece.CIRCLET: "circlet",
}

_STAT_KEYS = {
    artifact.StatKind.HP: "hp",
    artifact.StatKind.HP_RATE: "hp_",
    artifact.StatKind.ATK: "atk",
    artifact.StatKind.ATK_RATE: "atk_",
    artifact.StatKind.DEF: "def",
    artifact.StatKind.DEF_RATE: "def_",
    artifact.StatKind.CR: "critRate_",
    artifact.StatKind.CD: "critDMG_",
    artifact.StatKind.ER: "enerRech_",
    artifact.StatKind.EM: "eleMas",
    artifact.StatKind.HEALING: "heal_",
    artifact.StatKind.PHYSICAL_DMG: "physical_dmg_",
    artifact.StatKind.ANEMO_DMG: "anemo_dmg_",
    artifact.StatKind.GEO_DMG: "geo_dmg_",
    artifact.StatKind.ELECTRO_DMG: "electro_dmg_",
    artifact.StatKind.DENDRO_DMG: "dendro_dmg_",
    artifact.StatKind.HYDRO_DMG: "hydro_dmg_",
    artifact.StatKind.PYRO_DMG: "pyro_dmg_",
    artifact.StatKind.CRYO_DMG: "cryo_dmg_",
}

# Artifact sets not in the current GOOD schema (or unknown) are skipped
# with a warning at export time.
_SET_KEYS = {
    artifact.ArtifactSet.SILKEN_MOONS_SERENADE: "SilkenMoonsSerenade",
    artifact.ArtifactSet.NIGHT_OF_THE_SKYS_UNVEILING: "NightOfTheSkysUnveiling",
    artifact.ArtifactSet.A_DAY_CARVED_FROM_RISING_WINDS: "ADayCarvedFromRisingWinds",
    artifact.ArtifactSet.AUBADE_OF_MORNINGSTAR_AND_MOON: "AubadeOfMorningstarAndMoon",
    artifact.ArtifactSet.DISENCHANTMENT_IN_DEEP_SHADOW: "DisenchantmentInDeepShadow",
    artifact.ArtifactSet.CELESTIAL_GIFT: "CelestialGift",
    artifact.ArtifactSet.HEART_OF_THE_FURNACE: "HeartOfTheFurnace",
    artifact.ArtifactSet.SCARLET_PROOF: "ScarletProof",
    artifact.ArtifactSet.FINALE_OF_THE_DEEP_GALLERIES: "FinaleOfTheDeepGalleries",
    artifact.ArtifactSet.LONG_NIGHTS_OATH: "LongNightsOath",
    artifact.ArtifactSet.OBSIDIAN_CODEX: "ObsidianCodex",
    artifact.ArtifactSet.SCROLL_OF_THE_HERO_OF_CINDER_CITY: "ScrollOfTheHeroOfCinderCity",
    artifact.ArtifactSet.SONG_OF_DAYS_PAST: "SongOfDaysPast",
    artifact.ArtifactSet.UNFINISHED_REVERIE: "UnfinishedReverie",
    artifact.ArtifactSet.FRAGMENT_OF_HARMONIC_WHIMSY: "FragmentOfHarmonicWhimsy",
    artifact.ArtifactSet.NIGHTTIME_WHISPERS_IN_THE_ECHOING_WOODS: "NighttimeWhispersInTheEchoingWoods",
    artifact.ArtifactSet.GOLDEN_TROUPE: "GoldenTroupe",
    artifact.ArtifactSet.MARECHAUSSEE_HUNTER: "MarechausseeHunter",
    artifact.ArtifactSet.VOURUKASHAS_GLOW: "VourukashasGlow",
    artifact.ArtifactSet.NYMPHS_DREAM: "NymphsDream",
    artifact.ArtifactSet.DESERT_PAVILION_CHRONICLE: "DesertPavilionChronicle",
    artifact.ArtifactSet.FLOWER_OF_PARADISE_LOST: "FlowerOfParadiseLost",
    artifact.ArtifactSet.DEEPWOOD_MEMORIES: "DeepwoodMemories",
    artifact.ArtifactSet.GILDED_DREAMS: "GildedDreams",
    artifact.ArtifactSet.VERMILLION_HEREAFTER: "VermillionHereafter",
    artifact.ArtifactSet.ECHOES_OF_AN_OFFERING: "EchoesOfAnOffering",
    artifact.ArtifactSet.HUSK_OF_OPULENT_DREAMS: "HuskOfOpulentDreams",
    artifact.ArtifactSet.OCEAN_HUED_CLAM: "OceanHuedClam",
    artifact.ArtifactSet.EMBLEM_OF_SEVERED_FATE: "EmblemOfSeveredFate",
    artifact.ArtifactSet.SHIMENAWAS_REMINISCENCE: "ShimenawasReminiscence",
    artifact.ArtifactSet.TENACITY_OF_THE_MILLELITH: "TenacityOfTheMillelith",
    artifact.ArtifactSet.ARCHAIC_PETRA: "ArchaicPetra",
    artifact.ArtifactSet.NOBLESSE_OBLIGE: "NoblesseOblige",
    artifact.ArtifactSet.PALE_FLAME: "PaleFlame",
    artifact.ArtifactSet.RETRACING_BOLIDE: "RetracingBolide",
    artifact.ArtifactSet.THUNDERING_FURY: "ThunderingFury",
    artifact.ArtifactSet.THUNDER_SOOTHER: "Thundersoother",
    artifact.ArtifactSet.CRIMSON_WITCH_OF_FLAMES: "CrimsonWitchOfFlames",
    artifact.ArtifactSet.LAVAWALKER: "Lavawalker",
    artifact.ArtifactSet.VIRIDESCENT_VENERER: "ViridescentVenerer",
    artifact.ArtifactSet.MAIDEN_BELOVED: "MaidenBeloved",
    artifact.ArtifactSet.HEART_OF_DEPTH: "HeartOfDepth",
    artifact.ArtifactSet.BLIZZARD_STRAYER: "BlizzardStrayer",
    artifact.ArtifactSet.WANDERERS_TROUPE: "WanderersTroupe",
    artifact.ArtifactSet.GLADIATORS_FINALE: "GladiatorsFinale",
    artifact.ArtifactSet.BLOODSTAINED_CHIVALRY: "BloodstainedChivalry",
    artifact.ArtifactSet.EMPYREAN_SOJOURN: "EmpyreanSojourn",
    artifact.ArtifactSet.EPOCHAL_ADVENT: "EpochalAdvent",
    artifact.ArtifactSet.UNKNOW: None,
}


class GoodExporter:
    """GOOD (Genshin Open Object Descriptor) v3.

    Main stat values are not stored in the GOOD format; they are derived
    from rarity and level on load.
    """

    def load(self, path: str) -> list[artifact.Artifact]:
        with open(path, encoding="utf-8") as f:
            root = json.load(f)
        return _from_good_file(root)

    @classmethod
    def detect(cls, content: bytes) -> bool:
        try:
            root = json.loads(content.decode("utf-8"))
        except Exception:
            return False
        return isinstance(root, dict) and root.get("format") == _FORMAT

    def dump(self, path: str, artifacts: list[artifact.Artifact]) -> None:
        # Build the full document before writing, so a serialization error
        # never leaves a partially written file.
        root = _to_good_file(artifacts)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(root, f, ensure_ascii=False, indent=2)


def _to_good_file(artifacts: list[artifact.Artifact]) -> dict:
    return {
        "format": _FORMAT,
        "source": _SOURCE,
        "version": _VERSION,
        "artifacts": [
            good for art in artifacts if (good := _to_good_artifact(art)) is not None
        ],
    }


def _to_good_artifact(art: artifact.Artifact) -> dict | None:
    set_key = _SET_KEYS[art.set]
    if set_key is None:
        Log.warning(
            f"Skipping artifact: set {art.set.name} is not supported by the GOOD schema"
        )
        return None

    try:
        good = {
            "setKey": set_key,
            "slotKey": _SLOT_KEYS[art.piece],
            "level": art.level,
            "rarity": art.rarity,
            "mainStatKey": _to_good_stat_key(art.main_stat),
            "location": "",
            "lock": False,
            "substats": [_to_good_substat(stat) for stat in art.sub_stats],
        }
        if art.inactive_sub_stats:
            good["unactivatedSubstats"] = [
                _to_good_substat(stat) for stat in art.inactive_sub_stats
            ]
        return good
    except ValueError as e:
        Log.warning(f"Skipping artifact: {e}")
        return None


def _to_good_substat(stat: artifact.Stat) -> dict:
    return {
        "key": _to_good_stat_key(stat),
        "value": _to_good_value(stat),
    }


def _to_good_stat_key(stat: artifact.Stat) -> str:
    try:
        return _STAT_KEYS[stat.kind]
    except KeyError:
        raise ValueError(f"{stat.kind.name} is not a valid GOOD stat") from None


def _to_good_value(stat: artifact.Stat) -> float:
    value = stat.value if stat.kind.is_flat else stat.value * 100.0
    return round(value, 6)


_GOOD_SLOT_KEYS = {key: piece for piece, key in _SLOT_KEYS.items()}
_GOOD_STAT_KINDS = {key: kind for kind, key in _STAT_KEYS.items()}
_GOOD_SET_KEYS = {
    key: artifact_set for artifact_set, key in _SET_KEYS.items() if key is not None
}


def _from_good_file(root: dict) -> list[artifact.Artifact]:
    if root.get("format") != _FORMAT:
        raise ValueError(f"Unsupported GOOD format: {root.get('format')!r}")

    version = root.get("version")
    if not isinstance(version, int) or not 1 <= version <= _VERSION:
        raise ValueError(f"Unsupported GOOD version: {version!r}")

    return [
        art
        for raw in root.get("artifacts", [])
        if (art := _from_good_artifact(raw)) is not None
    ]


def _from_good_artifact(raw: dict) -> artifact.Artifact | None:
    try:
        set_key = raw.get("setKey")
        artifact_set = _GOOD_SET_KEYS.get(set_key)
        if artifact_set is None:
            raise ValueError(f"Unsupported GOOD setKey: {set_key!r}")

        slot_key = raw.get("slotKey")
        piece = _GOOD_SLOT_KEYS.get(slot_key)
        if piece is None:
            raise ValueError(f"Unsupported GOOD slotKey: {slot_key!r}")

        rarity = raw.get("rarity")
        if rarity not in (4, 5):
            raise ValueError(f"Unsupported GOOD rarity: {rarity!r}")

        level = raw.get("level")
        maximum_level = 16 if rarity == 4 else 20
        if not isinstance(level, int) or not 0 <= level <= maximum_level:
            raise ValueError(f"Unsupported GOOD level: {level!r} for rarity {rarity}")

        main_stat_key = raw.get("mainStatKey")
        main_kind = _GOOD_STAT_KINDS.get(main_stat_key)
        if main_kind is None:
            raise ValueError(f"Unsupported GOOD mainStatKey: {main_stat_key!r}")
        if main_kind not in MAIN_STAT_KINDS[piece]:
            raise ValueError(
                f"{main_stat_key!r} is not a valid main stat for {slot_key!r}"
            )

        return artifact.Artifact(
            set=artifact_set,
            piece=piece,
            rarity=rarity,
            level=level,
            main_stat=artifact.Stat(
                main_kind, main_stat_value(main_kind, rarity, level)
            ),
            sub_stats=[
                _from_good_substat(raw_substat)
                for raw_substat in raw.get("substats", [])
            ],
            inactive_sub_stats=[
                _from_good_substat(raw_substat)
                for raw_substat in raw.get("unactivatedSubstats", [])
            ],
        )
    except ValueError as e:
        Log.warning(f"Skipping artifact: {e}")
        return None


def _from_good_substat(raw: dict) -> artifact.Stat:
    stat_key = raw.get("key")
    kind = _GOOD_STAT_KINDS.get(stat_key)
    if kind is None:
        raise ValueError(f"Unsupported GOOD substat key: {stat_key!r}")
    if kind not in SUB_STAT_KINDS:
        raise ValueError(f"{stat_key!r} is not a valid GOOD substat")

    value = raw.get("value")
    if not isinstance(value, (int, float)) or isinstance(value, bool):
        raise ValueError(f"Invalid GOOD substat value: {value!r}")
    if not math.isfinite(value):
        raise ValueError(f"Invalid GOOD substat value: {value!r}")

    value = value / 100.0 if not kind.is_flat else value
    return artifact.Stat(kind, value)
