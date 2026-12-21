"""Unit tests for parse_aa.py pure functions.

The execution chain (parse -> sentinel -> CSV write) lives in ``main()``
and only runs when the module is invoked as a script, so importing
this module does NOT trigger network/file side effects. These tests
exercise the importable helpers directly.
"""
import os
import sys
import pytest

_REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_SCRIPTS = os.path.join(_REPO, "scripts")
if _SCRIPTS not in sys.path:
    sys.path.insert(0, _SCRIPTS)

import parse_aa  # noqa: E402


# ---- get() nested access ----

def test_get_simple():
    row = {"label": "GPT", "model": {"slug": "gpt", "creator": {"name": "OAI"}}}
    assert parse_aa.get(row, ("Model", "label")) == "GPT"
    assert parse_aa.get(row, ("Model Slug", "model", "slug")) == "gpt"
    assert parse_aa.get(row, ("Creator", "model", "creator", "name")) == "OAI"


def test_get_missing_path_returns_none():
    row = {"label": "X"}
    assert parse_aa.get(row, ("Model Slug", "model", "slug")) is None
    # non-dict intermediate -> None
    assert parse_aa.get(row, ("Label", "label", "deep")) is None


# ---- field_rates() / run_sentinel() ----

def _sentinel_row(label, all_filled=True):
    model = {
        f: (1.0 if all_filled else None)
        for f in parse_aa.SENTINEL_FIELDS
    }
    model["slug"] = label.lower()
    return {"label": label, "model": model}


def test_field_rates_full():
    rows = [_sentinel_row(f"M{i}") for i in range(900)]
    rates = parse_aa.field_rates(rows)
    assert set(rates) == set(parse_aa.SENTINEL_FIELDS)
    assert all(abs(v - 1.0) < 1e-9 for v in rates.values())


def test_field_rates_empty():
    rates = parse_aa.field_rates([])
    assert rates == {f: 0.0 for f in parse_aa.SENTINEL_FIELDS}


def test_run_sentinel_passes_on_full_data():
    rows = [_sentinel_row(f"M{i}") for i in range(900)]
    # should not raise; returns the rates dict
    rates = parse_aa.run_sentinel(rows)
    assert rates is not None


def test_run_sentinel_too_few_rows():
    rows = [_sentinel_row(f"M{i}") for i in range(10)]  # < MIN_ROWS
    try:
        parse_aa.run_sentinel(rows)
        assert False, "expected AssertionError for too-few rows"
    except AssertionError:
        pass


def test_run_sentinel_missing_field():
    # drop the 'label' key on one row -> sentinel should fire
    rows = [_sentinel_row(f"M{i}") for i in range(900)]
    del rows[0]["label"]
    try:
        parse_aa.run_sentinel(rows)
        assert False, "expected AssertionError for missing 'label'"
    except AssertionError:
        pass


def test_run_sentinel_disappeared_column():
    # one sentinel field entirely None -> below FIELD_RATE_MIN
    rows = [_sentinel_row(f"M{i}") for i in range(900)]
    for r in rows:
        r["model"]["terminalBench41"] = None
    with pytest.raises(AssertionError, match="字段哨兵触发"):
        parse_aa.run_sentinel(rows)


# ---- extract_via_rsc() ----

# _decode_rows_at is the real JSON-decoding primitive; it is pure
# (operates on a string), so we test it in-memory and avoid any
# temp-file I/O (the harness intercepts file deletion).

def _start(text):
    return text.index('"rows":[')


def test_decode_rows_at_parses_labeled():
    text = 'garbage "rows":[{"label":"A"},{"label":"B"}] trailing'
    rows = parse_aa._decode_rows_at(text, _start(text))
    assert rows is not None
    assert [r["label"] for r in rows] == ["A", "B"]


def test_decode_rows_at_returns_any_list_of_dicts():
    # label filtering happens in extract_via_rsc, not here
    text = '"rows":[{"x":1}]'
    rows = parse_aa._decode_rows_at(text, _start(text))
    assert rows == [{"x": 1}]


def test_decode_rows_at_invalid_json():
    text = '"rows":[not valid'
    assert parse_aa._decode_rows_at(text, _start(text)) is None


def test_decode_rows_at_list_of_non_dicts():
    # a JSON list, but elements are not dicts -> rejected
    text = '"rows":[1,2,3]'
    assert parse_aa._decode_rows_at(text, _start(text)) is None


def test_extract_via_rsc_missing_file():
    assert parse_aa.extract_via_rsc("/no/such/file.rsc") is None


# ---- build_cols() dynamic perf detection ----

def test_build_cols_detects_extra_perf():
    rows = [{
        "label": "A",
        "performance": {"medianOutputTokensPerSecond": 10, "weirdNew": 99},
    }]
    cols, extra = parse_aa.build_cols(rows)
    names = [c[0] for c in cols]
    assert "Median tok/s" in names
    assert extra == ["weirdNew"]
    # extra perf column appended with its raw key as both label and path
    assert ("weirdNew", "performance", "weirdNew") in cols


# ---- 新基准漏拉检测（AA 上新基准的早期信号） ----

def test_new_score_fields_are_pulled():
    """2026-11 AA 新增的评分字段必须进 CSV 列，否则永远拿不到。"""
    cols, _ = parse_aa.build_cols([{"label": "A", "model": {"scores": {}}}])
    names = {c[0] for c in cols}
    for col in ("FrontierCode 2.0", "HLE Diamond", "CritPt v2 Hard",
                "FrontierPhysics", "Terminal-Bench v4.1",
                "MLCR", "Terminal-Bench Science"):
        assert col in names


def test_unmapped_score_fields_flags_new_benchmark():
    """源里出现、列定义没登记的评分字段要被点名。"""
    rows = [{"model": {"scores": {"humanitys-last-exam": 0.5,
                                  "brand-new-bench": 0.7}}}]
    cols, _ = parse_aa.build_cols(rows)
    assert parse_aa.unmapped_score_fields(rows, cols) == ["brand-new-bench"]


def test_unmapped_score_fields_clean_when_all_registered():
    rows = [{"model": {"scores": {"frontiercode-2-0": 0.3, "hle-diamond": 0.2}}}]
    cols, _ = parse_aa.build_cols(rows)
    assert parse_aa.unmapped_score_fields(rows, cols) == []

# ---- 2026-11 AA slug 迁移：model.slug -> model.release.slug ----
#
# 上游把 slug 挪进 release 后，评分列照常有值、旧哨兵全过，但 join key 全空，
# merge 阶段一条 AA 指标都合不进来（CI 表现为 FrontierCode 2.0 有效样本 0）。

def test_model_slug_reads_release_path():
    row = {"label": "A", "model": {"release": {"slug": "gpt-6"}}}
    assert parse_aa.get(row, parse_aa.MODEL_SLUG_SPEC) == "gpt-6"


def test_model_slug_falls_back_to_legacy_path():
    row = {"label": "A", "model": {"slug": "gpt-6"}}
    assert parse_aa.get(row, parse_aa.MODEL_SLUG_SPEC) == "gpt-6"


def test_build_cols_model_slug_uses_both_paths():
    rows = [{"label": "A", "model": {"release": {"slug": "new"}}},
            {"label": "B", "model": {"slug": "old"}}]
    cols, _ = parse_aa.build_cols(rows)
    spec = next(c for c in cols if c[0] == "Model Slug")
    assert [parse_aa.get(r, spec) for r in rows] == ["new", "old"]


def test_run_sentinel_join_key_broken():
    """slug 路径漂移必须在此拦下，不能漏到 merge/imputation。"""
    rows = [_sentinel_row(f"M{i}") for i in range(900)]
    for r in rows:
        r["model"].pop("slug")
        r["model"]["release"] = {"slug": None}
    with pytest.raises(AssertionError, match="join key 哨兵触发"):
        parse_aa.run_sentinel(rows)


# ---- 新结构 (initialRows 与 model.scores) 支持测试 ----

def test_get_nested_fallback():
    # 测试嵌套路径候选回退
    row_new = {"label": "M1", "model": {"scores": {"humanitys-last-exam": 0.85}}}
    row_old = {"label": "M2", "model": {"hle": 0.80}}
    spec = ("HLE", ("model", "scores", "humanitys-last-exam"), ("model", "hle"))
    assert parse_aa.get(row_new, spec) == 0.85
    assert parse_aa.get(row_old, spec) == 0.80


def test_field_rates_scores_dict():
    # 测试在新版 scores 字典结构下的全覆盖率计算
    new_scores = {
        "gdpval-aa-normalized": 1200.0,
        "terminalbench-hard": 0.5,
        "terminalbench-4-1": 0.6,
        "scicode": 0.7,
        "artificial-analysis-long-context-reasoning": 0.8,
        "ifbench": 0.6,
        "humanitys-last-exam": 0.9,
        "aa-briefcase": 1500.0,
        "omniscience-accuracy": 0.85,
        "omniscience-non-hallucination": 0.90,
    }
    rows = [{
        "label": f"M{i}",
        "model": {"slug": f"m{i}", "omniscience": 25.0, "scores": new_scores}
    } for i in range(500)]
    rates = parse_aa.field_rates(rows)
    assert set(rates) == set(parse_aa.SENTINEL_FIELDS)
    assert all(abs(v - 1.0) < 1e-9 for v in rates.values())
    assert parse_aa.run_sentinel(rows) is not None
