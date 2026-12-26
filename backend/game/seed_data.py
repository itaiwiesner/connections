"""Eight original puzzles loaded by the seed command (newest first)."""

from __future__ import annotations

import typing as t

type PuzzleData = dict[str, t.Any]

SEED_PUZZLES: list[PuzzleData] = [
    {
        "difficulty": "easy",
        "groups": [
            {
                "level": 1,
                "title": "Citrus fruits",
                "words": ["LEMON", "LIME", "GRAPEFRUIT", "YUZU"],
            },
            {
                "level": 2,
                "title": "Things with a stem",
                "words": ["WINEGLASS", "BROCCOLI", "CHERRY", "FLOWER"],
            },
            {
                "level": 3,
                "title": "___ board",
                "words": ["KEYBOARD", "CUTTING", "SKATE", "BILLBOARD"],
            },
            {
                "level": 4,
                "title": "Words before 'cake'",
                "words": ["PAN", "FISH", "CHEESE", "BIRTHDAY"],
            },
        ],
    },
    {
        "difficulty": "easy",
        "groups": [
            {
                "level": 1,
                "title": "Birds",
                "words": ["ROBIN", "SPARROW", "HERON", "FINCH"],
            },
            {
                "level": 2,
                "title": "Fictional detectives",
                "words": ["SHERLOCK", "POIROIT", "MARPLE", "COLUMBO"],
            },
            {
                "level": 3,
                "title": "Compounds with 'sand'",
                "words": ["SANDPAPER", "SANDCASTLE", "SANDDUNE", "SANDWICH"],
            },
            {
                "level": 4,
                "title": "Sound like a letter",
                "words": ["ARE", "YOU", "SEE", "EYE"],
            },
        ],
    },
    {
        "difficulty": "medium",
        "groups": [
            {
                "level": 1,
                "title": "Tree parts",
                "words": ["BARK", "ROOT", "TRUNK", "LEAF"],
            },
            {
                "level": 2,
                "title": "Board games",
                "words": ["CHESS", "MONOPOLY", "SCRABBLE", "CLUE"],
            },
            {
                "level": 3,
                "title": "Words before 'light'",
                "words": ["FLASH", "MOON", "SUN", "HEAD"],
            },
            {
                "level": 4,
                "title": "Things with a bow",
                "words": ["ARROW", "TIE", "SHIP", "VIOLIN"],
            },
        ],
    },
    {
        "difficulty": "medium",
        "groups": [
            {
                "level": 1,
                "title": "Pasta shapes",
                "words": ["PENNE", "FUSILLI", "RIGATONI", "ORZO"],
            },
            {
                "level": 2,
                "title": "Greek gods",
                "words": ["ZEUS", "HERA", "ATHENA", "POSEIDON"],
            },
            {
                "level": 3,
                "title": "___ phone",
                "words": ["MOBILE", "TELE", "SMART", "PAY"],
            },
            {
                "level": 4,
                "title": "End in 'gh', sound different",
                "words": ["THOUGH", "THROUGH", "ROUGH", "COUGH"],
            },
        ],
    },
    {
        "difficulty": "medium",
        "groups": [
            {
                "level": 1,
                "title": "Spices",
                "words": ["CUMIN", "PAPRIKA", "CLOVE", "CARDAMOM"],
            },
            {
                "level": 2,
                "title": "String instruments",
                "words": ["VIOLA", "HARP", "GUITAR", "CELLO"],
            },
            {
                "level": 3,
                "title": "Words before 'ball'",
                "words": ["BASKET", "FOOT", "BASE", "VOLLEY"],
            },
            {
                "level": 4,
                "title": "Silent 'k' before 'n'",
                "words": ["KNEE", "KNIFE", "KNOT", "KNOW"],
            },
        ],
    },
    {
        "difficulty": "hard",
        "groups": [
            {
                "level": 1,
                "title": "Flowers",
                "words": ["TULIP", "DAISY", "IRIS", "PEONY"],
            },
            {
                "level": 2,
                "title": "Ocean creatures",
                "words": ["OCTOPUS", "SQUID", "CRAB", "URCHIN"],
            },
            {
                "level": 3,
                "title": "___ code",
                "words": ["ZIP", "AREA", "POSTAL", "MORSE"],
            },
            {
                "level": 4,
                "title": "Things you can catch",
                "words": ["COLD", "FISH", "TRAIN", "BUS"],
            },
        ],
    },
    {
        "difficulty": "hard",
        "groups": [
            {
                "level": 1,
                "title": "Breakfast foods",
                "words": ["PANCAKE", "WAFFLE", "OATMEAL", "MUFFIN"],
            },
            {
                "level": 2,
                "title": "Parts of a clock",
                "words": ["HOUR", "MINUTE", "PENDULUM", "DIAL"],
            },
            {
                "level": 3,
                "title": "Endings for 'ship'",
                "words": ["SPACE", "AIR", "FRIEND", "RELATION"],
            },
            {
                "level": 4,
                "title": "Sound like numbers",
                "words": ["WON", "TOO", "FOR", "ATE"],
            },
        ],
    },
    {
        "difficulty": "hard",
        "groups": [
            {
                "level": 1,
                "title": "Garden tools",
                "words": ["SPADE", "HOE", "RAKE", "TROWEL"],
            },
            {
                "level": 2,
                "title": "Colors",
                "words": ["AMBER", "INDIGO", "CRIMSON", "TEAL"],
            },
            {
                "level": 3,
                "title": "Compounds with 'sun'",
                "words": ["SUNBURN", "SUNRISE", "SUNSET", "SUNFLOWER"],
            },
            {
                "level": 4,
                "title": "Things that have keys",
                "words": ["PIANO", "LOCK", "MAP", "KEYBOARD"],
            },
        ],
    },
]
