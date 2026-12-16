"""Characterization tests for the EN overlay (tools/build_en_overlay.py output).

Stdlib-only so they run anywhere: python -m pytest tests/ -q
"""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CJK = re.compile(r"[\u4e00-\u9fff\u3400-\u4dbf]")


def load(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def strings_of(v):
    if isinstance(v, str):
        return [v]
    if isinstance(v, list):
        out = []
        for x in v:
            out += strings_of(x)
        return out
    return []


def en_pipeline(fname):
    return load(ROOT / "assets/resource_en/pipeline" / fname)


def test_node_parity_with_cn():
    for pf in sorted((ROOT / "assets/resource_en/pipeline").glob("*.json")):
        cn = load(ROOT / "assets/resource/pipeline" / pf.name)
        en = load(pf)
        assert set(en) == set(cn), pf.name


def test_no_cjk_expected_in_en_pipelines():
    for pf in sorted((ROOT / "assets/resource_en/pipeline").glob("*.json")):
        for node_name, node in load(pf).items():
            for s in strings_of(node.get("expected", [])):
                assert not CJK.search(s), f"{pf.name}:{node_name} -> {s!r}"


def test_key_node_translations():
    assert "End Game" in en_pipeline("General.json")["EndGame"]["expected"]
    assert "Sortie" in en_pipeline("Battle.json")["Sally"]["expected"]
    assert "Recruit x10" in en_pipeline("Lottery.json")["ConfirmLottery"]["expected"]
    # EN crops the plural: OCR reads "Mission" for the "Missions" label, and the
    # shorter string still matches the longer one, so this is the LIVE value.
    assert "Mission" in en_pipeline("Mission.json")["Mission"]["expected"]
    assert "Gift Box" in en_pipeline("Gift.json")["GiftBox"]["expected"]
    assert "Basic Training" in en_pipeline("Battle.json")["ArenaTraining"]["expected"]


def test_en_screen_wiring():
    battle = en_pipeline("Battle.json")
    main_story = battle["MainStory"]
    assert "Scenario" in main_story["expected"]
    assert main_story["roi"] == [481, 530, 240, 115]
    stones = battle["ConsumeAPStones"]
    assert stones["recognition"] == "And"
    assert any(s.get("recognition") == "OCR" and s.get("expected") == ["Use Lifestones"]
               for s in stones["all_of"])
    assert any(s.get("recognition") == "ColorMatch" for s in stones["all_of"])
    iface = load(ROOT / "assets/interface.json")
    maze = iface["option"]["Story Maze Stage"]["cases"][0]["pipeline_override"]["SelectStageType"]
    assert maze["expected"] == "Relive Memories"
    backup = iface["option"]["Stamina / Ticket"]["cases"][1]["pipeline_override"]["ConsumeAPStones"]
    assert backup["all_of"][0]["expected"] == ["Use Reserve Life Points"]
    assert battle["ArenaTraining"]["expected"] == ["Basic Training", "Arena Training"]
    arena = next(t for t in iface["task"] if t["name"] == "Arena Training Farming")
    assert arena["pipeline_override"]["SelectStageType"]["expected"] == "Arena"
    assert arena["pipeline_override"]["StartFight"]["expected"] == "Sortie"


def test_en_story_and_recruit_wiring():
    gen = en_pipeline("General.json")
    # EN confirmation dialogs say "Confirm"; every [JumpBack]OK expects that too.
    assert "Confirm" in gen["OK"]["expected"]
    # The hub hides its bottom bar behind the idle dialogue; AtHomepage accepts
    # the cat's "???" name tag and SkipHomepageDialogue dismisses it.
    home = gen["AtHomepage"]
    assert home["recognition"] == "Or"
    assert any(n.get("expected") == ["\\?\\?\\?"] for n in home["any_of"])
    assert gen["SkipHomepageDialogue"]["expected"] == ["\\?\\?\\?"]
    # EN drops the "Tap screen to proceed" hint, so the story chains end with a
    # blind click instead of relying on the OCR fallback alone.
    click = "[JumpBack]Click"
    for fname, names in {
        "Dungeon.json": ["SelectTime", "MainStoryDungeon", "NextTimePeriod",
                         "RunRight", "RunLeft"],
        "Battle.json": ["StartBattle", "Sally"],
    }.items():
        pipe = en_pipeline(fname)
        for name in names:
            assert pipe[name]["next"][-1] == click, f"{fname}:{name}"
    # Recruit: the hub label moves with the hub layout, and EN reads "Recruit".
    # The idle cat dialogue hides the bottom bar, so both hub entries also
    # accept (and click away) its "???" name tag.
    lot = en_pipeline("Lottery.json")
    assert lot["Lottery"]["recognition"] == "Or"
    assert len(lot["Lottery"]["any_of"]) == 4  # hub x2 + Recruit title + idle dialogue
    assert any(n.get("expected") == ["\\?\\?\\?"] for n in lot["Lottery"]["any_of"])
    assert "Recruit" in lot["AtLottery"]["expected"]
    assert "Recruitment" in lot["AtLottery1"]["expected"]
    s_c = en_pipeline("Battle.json")["StrengthenAndCultivate"]
    assert s_c["recognition"] == "Or"
    assert any(n.get("expected") == ["\\?\\?\\?"] for n in s_c["any_of"])
    # EN Arena results screen title is "Battle Results" (OCR clips it to
    # "Battle Result" in the [0,0,217,112] roi), not CN's 奖励/Rewards.
    assert "Battle Result" in en_pipeline("Battle.json")["EndFight"]["expected"]


def test_space_normalization_replace_pairs():
    gift_box = en_pipeline("Gift.json")["GiftBox"]
    assert ["GiftBox", "Gift Box"] in gift_box.get("replace", [])
    select_boss = en_pipeline("Battle.json")["SelectBoss"]
    assert ["AbyssalCrusher", "Abyssal Crusher"] in select_boss.get("replace", [])
    orb = en_pipeline("Battle.json")["SelectOrbBoss"]
    assert ["ExoObserverR", "Exo Observer R"] in orb.get("replace", [])
    assert ["NihilRectusB", "Nihil Rectus B"] in orb.get("replace", [])


def test_text_templates_converted_to_ocr():
    assert en_pipeline("Mission.json")["WeeklyMission"]["recognition"] == "OCR"
    assert "template" not in en_pipeline("Mission.json")["WeeklyMission"]
    getgift = en_pipeline("Gift.json")["GetGift"]
    # CN matched a text template; EN reads the label, and gates on the pill colour
    # so a greyed-out Claim All cannot match (same shape as Mission:GetReward).
    assert getgift["recognition"] == "And"
    assert "template" not in getgift
    assert any(s.get("recognition") == "OCR" and "Claim" in (s.get("expected") or [])
               for s in getgift["all_of"])
    assert any(s.get("recognition") == "ColorMatch" for s in getgift["all_of"])
    assert en_pipeline("General.json")["LoginButton"]["recognition"] == "OCR"
    assert en_pipeline("Lottery.json")["FreeLottery"]["recognition"] == "OCR"


def test_all_referenced_templates_exist():
    imgs = {p.name for p in (ROOT / "assets/resource_en/image").iterdir() if p.is_file()}
    for pf in sorted((ROOT / "assets/resource_en/pipeline").glob("*.json")):
        for node in load(pf).values():
            for t in strings_of(node.get("template", [])):
                assert t in imgs, f"{pf.name}: missing template {t}"


def test_interface_en_resource_and_no_cjk_expected():
    iface = load(ROOT / "assets/interface.json")
    res = iface["resource"]
    assert [r["name"] for r in res] == ["Bilibili (CN)", "Global"]
    assert res[0]["path"] == ["{PROJECT_DIR}/resource"]
    assert res[1]["path"] == ["{PROJECT_DIR}/resource", "{PROJECT_DIR}/resource_en"]
    bad = []

    def walk(v):
        if isinstance(v, dict):
            for k, x in v.items():
                if k == "expected":
                    bad.extend(s for s in strings_of(x) if CJK.search(s))
                else:
                    walk(x)
        elif isinstance(v, list):
            for i in v:
                walk(i)

    for t in iface["task"]:
        assert t.get("resource") in (["Bilibili (CN)"], ["Global"]), t["name"]
        if t["resource"] == ["Global"]:
            walk(t)
    for k, v in iface["option"].items():
        assert v.get("resource") in (["Bilibili (CN)"], ["Global"]), k
        if v["resource"] == ["Global"]:
            walk(v)
    assert bad == []


def test_bilibili_setting_is_original_maa_hbr():
    iface = load(ROOT / "assets/interface.json")
    base = load(ROOT / "assets/interface_cn.json")
    cn_tasks = [t for t in iface["task"] if t["resource"] == ["Bilibili (CN)"]]
    global_tasks = [t for t in iface["task"] if t["resource"] == ["Global"]]
    assert len(cn_tasks) == len(global_tasks) == len(base["task"]) == 21
    # Bilibili tasks/options are the untouched upstream ones (only a resource
    # filter added); Global carries the EN translations and EN pipeline fixes.
    for t in cn_tasks:
        src = next(b for b in base["task"] if b["name"] == t["name"])
        assert {k: v for k, v in t.items() if k != "resource"} == src
    for k, src in base["option"].items():
        got = iface["option"][k]
        assert got.get("resource") == ["Bilibili (CN)"]
        assert {kk: vv for kk, vv in got.items() if kk != "resource"} == src
    cn_names = {t["name"] for t in cn_tasks}
    assert "竞技场挂机" in cn_names and "Arena Training Farming" in {t["name"] for t in global_tasks}
    # CN-specific overrides stay Chinese on the Bilibili set; EN strings on Global.
    cn_arena = next(t for t in cn_tasks if t["name"] == "竞技场挂机")
    assert CJK.search(cn_arena["pipeline_override"]["SelectStageType"]["expected"])
    en_arena = next(t for t in global_tasks if t["name"] == "Arena Training Farming")
    assert en_arena["pipeline_override"]["SelectStageType"]["expected"] == "Arena"


def test_interface_descriptions_translated():
    iface = load(ROOT / "assets/interface.json")
    for t in iface.get("task", []):
        if t.get("resource") != ["Global"]:
            continue
        d = t.get("description") or ""
        assert not CJK.search(d), f"{t.get('name')}: {d!r}"


def test_interface_option_refs_resolve():
    iface = load(ROOT / "assets/interface.json")
    opt_keys = set(iface.get("option", {}).keys())
    for t in iface.get("task", []):
        for o in t.get("option", []) or []:
            assert o in opt_keys, f"{t.get('name')} -> missing option {o}"
            assert iface["option"][o]["resource"] == t["resource"], f"{t.get('name')} -> {o}"


def test_validate_script_passes():
    r = subprocess.run(
        [sys.executable, str(ROOT / "tools/validate_en_overlay.py")],
        cwd=ROOT, capture_output=True, text=True, timeout=120,
    )
    assert r.returncode == 0, r.stdout + r.stderr
