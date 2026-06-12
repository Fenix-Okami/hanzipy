# coding:utf-8
import csv
import re
from pathlib import Path

from hanzipy.decomposer import HanziDecomposer
from hanzipy.dictionary import HanziDictionary

CURRENT_DIR = Path(__file__).parent.parent


def test_cedict_entries_from_start_of_file_are_loaded():
    dictionary = HanziDictionary()

    assert dictionary.definition_lookup("B\u7ad9") == [
        {
            "traditional": "B\u7ad9",
            "simplified": "B\u7ad9",
            "pinyin": "B zhan4",
            "definition": (
                "(coll.) Bilibili, Chinese video-sharing website featuring scrolled "
                "user comments \u5f48\u5e55|\u5f39\u5e55[dan4 mu4] overlaid on the videos"
            ),
        }
    ]

    result = dictionary.definition_lookup(
        "2019\u51a0\u72b6\u75c5\u6bd2\u75c5"
    )
    assert result[0]["traditional"] == "2019\u51a0\u72c0\u75c5\u6bd2\u75c5"


def test_lookup_supports_traditional_variants_and_extension_a():
    dictionary = HanziDictionary()

    assert dictionary.definition_lookup("\u5f8c") == [
        {
            "traditional": "\u5f8c",
            "simplified": "\u540e",
            "pinyin": "hou4",
            "definition": "back/behind/rear/afterwards/after/later/post-",
        }
    ]

    assert dictionary.definition_lookup("\u3a66") == [
        {
            "traditional": "\u3a66",
            "simplified": "\u643a",
            "pinyin": "xie2",
            "definition": "old variant of \u651c|\u643a[xie2]",
        }
    ]


def test_irregular_phonetics_are_loaded_for_components():
    dictionary = HanziDictionary()

    assert dictionary.get_pinyin("\u9fb0") == ["zou3"]


def test_radical_decomposition_resolves_one_component_aliases():
    decomposer = HanziDecomposer()
    result = decomposer.decompose("\u662f")

    assert result["radical"] == ["\u65e5", "\u4e00", "\u6b62"]
    assert "\u9fb0" not in result["radical"]


def test_character_frequency_csv_has_no_spreadsheet_date_pinyin():
    pattern = re.compile(
        r"(^|/)\d{1,2}-"
        r"(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)"
        r"(/|$)"
    )
    filepath = CURRENT_DIR / "data" / "chinese_charfreq_simpl_trad.csv"

    with open(filepath, encoding="utf-8", newline="") as freq_file:
        reader = csv.DictReader(freq_file)
        invalid_rows = [
            row["serial_number"]
            for row in reader
            if pattern.search(row["pinyin"])
        ]

    assert invalid_rows == []
