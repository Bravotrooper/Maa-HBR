"""Build the EN (Global) resource overlay for Maa-HBR.

Copies assets/resource/pipeline/*.json to assets/resource_en/pipeline/*.json
applying EN node patches, copies images, installs the en_us PPOCR model set
(det=zh_cn, rec=en_us per MaaCommonAssets README), patches assets/interface.json
with an EN resource entry + EN override strings/labels, and writes
docs/en-adaptation/string-mapping.md documenting every CN->EN decision.

CN pipelines under assets/resource/ are never modified. interface.json IS
modified (EN-targeted fork build; see docs/en-adaptation/README.md).
Run from repo root: python tools/build_en_overlay.py
"""
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC_PIPE = ROOT / "assets" / "resource" / "pipeline"
SRC_IMG = ROOT / "assets" / "resource" / "image"
EN_ROOT = ROOT / "assets" / "resource_en"
EN_PIPE = EN_ROOT / "pipeline"
EN_IMG = EN_ROOT / "image"
EN_MODEL = EN_ROOT / "model" / "ocr"
COMMON = ROOT / "assets" / "MaaCommonAssets" / "OCR" / "ppocr_v4"

# node patches: {file: {node: {key: value}}} ; value None deletes the key.
# Evidence codes: UI=<LoadLocalizeTextConfig key>, M=<MasterLocalize label>,
# C=candidate, needs screenshot verification (see string-mapping.md).
NODE_PATCHES = {
    "General.json": {
        "EndGame": {"expected": ["End Game"]},
        "AcceptAgreement": {"expected": ["Agree"]},
        # The EN title art spaces its letters out and fades them, so OCR reads
        # "TAP" alone (verified live 2026-12-15). Key off the logo words instead:
        # "IHEAVEN"/"BURNS"/"RED" read at 0.90-0.99.
        "Login": {"expected": ["Tap to Start", "BURNS", "HEAVEN"]},
        "LoginButton": {"recognition": "OCR", "expected": ["Tap to Start", "BURNS", "HEAVEN"], "template": None, "threshold": None},
        # CN detects the homepage with templates of its day-panel/left area, which
        # do not exist on the EN layout. The HOME button (bottom right) is present
        # on the EN homepage and reads cleanly as "HOME".
        "AtHomepage": {"recognition": "OCR", "roi": [1040, 600, 230, 110], "expected": ["HOME"], "template": None, "threshold": None},
        # EndHomepage was the terminal state (homepage with the idle dialogue
        # dismissed) via a CN template crop; it never matches the EN layout, so
        # AtHomepage retried until recognition_timeout. Same EN marker instead.
        "EndHomepage": {"recognition": "OCR", "roi": [1040, 600, 230, 110], "expected": ["HOME"], "template": None, "threshold": None},
        "HomepageButton": {"expected": ["HOME"]},
        "ClickScreen": {"expected": ["Tap screen to proceed", "Tap to Start"]},
        "Menu": {"expected": ["Menu"]},
        "UnitButton": {"expected": ["Squads"]},
        "ExitMenu": {"expected": ["Squads", "Character", "Memorias", "Inventory"]},
        "Cancel": {"expected": ["Cancel"]},
        "SkipTimeLimitShop": {"expected": ["Limited-Time Shop", "Limited Shop", "Shop"]},
        "SkipBaseball": {"expected": ["Bunt", "Hit and Run"]},
        "GetCommonReward": {"expected": ["Claim"]},
    },
    "Gift.json": {
        # The EN hub has no gift button: gifts live behind the Menu dial
        # (verified on the live client 2026-12-15: Menu -> Gift -> Gift Box).
        # `Gift` therefore opens the Menu, and the EN-only `GiftMenu` node takes
        # the dial entry -- see EXTRA_NODES.
        "Gift": {"recognition": "OCR", "roi": [56, 595, 97, 92],
                 "expected": ["Menu"], "next": ["GiftMenu", "Gift"]},
        "GiftBox": {"expected": ["Gift Box"]},
        # "Claim All" is drawn grey with nothing to claim and OCR still reads it,
        # so an OCR-only node would click a dead pill forever (the Mission:GetReward
        # bug). Gate on the pill fill: enabled S 125-140, disabled S 38-51.
        "GetGift": {
            "recognition": "And",
            "action": "Click",
            "post_wait_freezes": 500,
            "template": None,
            "expected": None,
            "roi": None,
            "all_of": [
                {"recognition": "OCR", "expected": ["Claim", "Receive"],
                 "roi": [987, 606, 242, 55]},
                {"recognition": "ColorMatch", "method": 40,
                 "roi": [987, 606, 242, 55],
                 "lower": [0, 80, 60], "upper": [179, 255, 255],
                 "count": 150},
            ],
            "box_index": 0,
        },
        "GetConfirm": {"expected": ["Claim"]},
        "GetCancel": {"expected": ["Cancel"]},
        "HasWeeklyFreeGift": {"expected": ["Free Gift"]},
        "PurchaseWeeklyFreeGift": {"expected": ["Weekly Free Gift"]},
        "ConfirmPurchase": {"expected": ["Purchase"]},
    },
    "Lottery.json": {
        "Lottery": {"expected": ["Recruitment", "Lottery", "Recruit"]},
        "AtLottery1": {"expected": ["Recruitment", "Lottery", "Recruit"]},
        "TraverseLottery": {"expected": ["Remaining", "Recruitment", "Step", "Recruit"]},
        "FreeLottery": {"recognition": "OCR", "expected": ["Free", "Recruit", "Draw"], "template": None, "threshold": None},
        "FreeLotteryTag": {"expected": ["Free", "1 Free"]},
        "ConfirmLottery": {"expected": ["Recruit x10"]},
    },
    "Mission.json": {
        # EN puts the "Missions" label a few px left of the CN ROI, which clipped
        # the M and made OCR read "lissions" (verified live 2026-12-15).
        # EN breadcrumb/label "Missions" crops as "Mission" in OCR (s dropped,
        # verified live 2026-12-15); "Mission" is a substring so it matches both.
        "Mission": {"expected": ["Mission"], "roi": [270, 553, 223, 167]},
        # "Claim All" stays on screen when every mission is incomplete, so OCR alone
        # matched the disabled (grey) button and MissionPopup looped forever. The CN
        # node matched a template of the *enabled* pink button; EN re-adds that check
        # as ColorMatch on saturation (disabled pill is grey: S<=52, enabled is S~133).
        "GetReward": {
            "recognition": "And",
            "roi": None,
            "all_of": [
                {"recognition": "OCR", "expected": ["Claim", "Receive"],
                 "roi": [949, 556, 310, 153]},
                {"recognition": "ColorMatch", "method": 40,
                 "roi": [949, 556, 310, 153],
                 "lower": [0, 80, 60], "upper": [179, 255, 255], "count": 400},
            ],
            "box_index": 0,
            "template": None,
        },
        "MonthlyMission": {"expected": ["Monthly Missions", "Monthly"]},
        "DailyMission": {"expected": ["Pass", "Light Pass", "Premium Pass"]},
        "ConfirmAtDailyMission": {"expected": ["Mission"]},
        "WeeklyMission": {"recognition": "OCR", "expected": ["Daily"], "template": None, "threshold": None},
        "AccumulatedMission": {"recognition": "OCR", "expected": ["Weekly"], "template": None, "threshold": None},
        "ChallengeMission": {"recognition": "OCR", "expected": ["Milestones", "Challenges"], "template": None, "threshold": None},
        # CN clicks x=1017 (inside its Event tab); on the EN strip that is the gap
        # between Event and Limited Time, so aim at the EN Event tab centre.
        "EventMission": {"recognition": "OCR", "expected": ["Challenge"], "template": None, "threshold": None,
                         "target": [944, 140, 12, 12]},
        "LimitedTimeMission": {"recognition": "OCR", "expected": ["Event"], "template": None, "threshold": None},
        "BackToHomepage": {"recognition": "OCR", "expected": ["Limited-Time", "Limited Time", "Limited"], "template": None, "threshold": None},
        "EnterRewardMission": {"expected": ["Reward Missions", "Bonus Missions", "Incentive Missions"]},
        "GetReward1": {"recognition": "OCR", "expected": ["Claim", "Receive"], "template": None},
    },
    "Battle.json": {
        "MainStory": {"expected": ["Story", "Main Story"]},
        "StrengthenAndCultivate": {"expected": ["Enhance"]},
        "Event": {"expected": ["Event"]},
        "SelectEvent": {"expected": ["Open", "Now Open", "Available"]},
        "EnterEventPrismBattle": {"expected": ["Event Prism Battle"]},
        "SelectOrbBossType": {"expected": ["Orb Boss", "OrbBoss"]},
        "SelectBoss": {"replace": None},
        "SelectDungeonType": {"expected": ["Caverns of Cultivation", "Cultivation"]},
        "SelectDungeonLevel": {"expected": ["Caverns of Fire"]},
        "ArenaTraining": {"expected": ["Arena Training", "Hyperbolic Time Arena"]},
        "StartFight": {"expected": ["Fight", "Squad Formation", "Challenge"]},
        "AtConfirmConsumeRate": {"expected": ["Reward", "Rate"]},
        "ConsumeAPStones": {"expected": ["Stamina Stone", "Recovery Stone", "Stamina Recovery"]},
        "ApNotEnough": {"expected": ["Insufficient Stamina", "Not Enough Stamina", "Out of Stamina"]},
        "Sally": {"expected": ["Sortie"]},
        "EndFight": {"expected": ["Rewards"]},
        "GiveUp": {"expected": ["Give Up"]},
        "FightAgain": {"expected": ["Fight Again"]},
        "EndAutoSweep": {"expected": ["Quit Automatic Battle Mode"]},
        "EndAutoSweepButton": {"expected": ["End Training"]},
        "AutoSweepButton": {"expected": ["Auto Battle", "Auto"]},
    },
    "Casual.json": {
        "StartCasual": {"expected": ["Casual"]},
        "EnterArtsBattle": {"expected": ["Arts Battles", "Arts Battle"]},
        "SelectArtsBattleMode": {"expected": ["Arts Battles", "Arts Battle"]},
        "SelectArtsBattleNormal": {"expected": ["Battle", "Fight"]},
        "SelectArtsBattleEndless": {"expected": ["Endless"]},
        "SwipeToTop": {"expected": ["Season Pts.", "Season Points"]},
        "SelectUnitButton": {"expected": ["Select Squad"]},
        "StartArtsBattle": {"expected": ["Challenge"]},
        "EndArtsBattle": {"expected": ["Rewards"]},
    },
    "Dungeon.json": {
        "StartFromTheMiddle": {"expected": ["Flashback", "Start from the Middle"]},
        "SelectNormalStory": {"expected": ["Flashback"]},
        "NextTimePeriod": {"expected": ["Next Period"]},
        "RunRight": {"expected": ["Proceed"]},
        "RunLeft": {"expected": ["Proceed"]},
    },
}

# Nodes that exist only on EN. The Global client moves a few entries off the hub
# onto the Menu dial, so the CN chain needs one extra hop; the node-name parity
# check allows exactly these.
EXTRA_NODES = {
    "Gift.json": {
        "GiftMenu": {
            "recognition": "OCR",
            # Dial entry for the gift box: icon centres at ~(659,408) and the
            # label reads at ~(684,468) in 1280x720 pipeline space (mapped from a
            # live 1926x1131 capture, cross-checked against ExitMenu's ROI).
            # OCR the label (the reliable half), click up into the icon.
            "roi": [640, 440, 110, 60],
            "expected": ["Gift"],
            "action": "Click",
            "target_offset": [0, -30, 0, 0],
            "post_wait_freezes": 800,
            "next": ["GiftBox", "GiftMenu"],
        }
    },
}

# space-normalization pairs for nodes whose expected comes from interface overrides
EXTRA_REPLACE = {
    "SelectBoss": ["Abyssal Crusher", "Alloy Crusher", "Hail Gorgon", "Pyle Golem T", "Veiled Charon O"],
    "SelectOrbBoss": [f"Exo Observer {c}" for c in "RBYWP"] + [f"Nihil Rectus {c}" for c in "RBYWP"] + [f"Amon {c}" for c in "RBYWP"],
    "SelectStageType": ["Prism Battle", "Jewel Prism Battle", "Garden of Memories", "Hyperbolic Time Arena"],
    "SelectDungeonType": ["Oubliette of Tears", "Gardens of Sacred Rings"],
    "SelectDungeonLevel": ["Caverns of Ice", "Caverns of Thunder", "Caverns of Light", "Caverns of Darkness", "Gold Skitterer Hive", "Garden of Thunderstrikes"],
    "SelectEvent": ["Now Open"],
    "SelectStory": ["Chapter 2"],
    "PreviousStory": ["Chapter 3", "Chapter 4", "Chapter 5"],
    "NextStory": ["Chapter 1"],
}

# interface.json `expected` replacements (exact string -> str or list)
IFACE_EXPECTED = {
    "棱镜战": "Prism Battle",
    "宝石棱镜战": "Jewel Prism Battle",
    "光球BOSS": "Orb Boss",
    "废域": "Garden of Memories",
    "开放中": ["Open", "Now Open"],
    "精选": "Featured",
    "跳过": "Skip",
    "宝珠迷宫": "Oubliette of Tears",
    "圣环之庭": "Gardens of Sacred Rings",
    "B46-B50": "L46~L50",
    "竞技场": "Hyperbolic Time Arena",
    "出击": "Sortie",
    "追溯过去": "Flashback",
    "第二章": "Chapter 2",
    "第三章": "Chapter 3",
    "第四章": "Chapter 4",
    "第五章": "Chapter 5",
    "序章": "Prologue",
    "第一章": "Chapter 1",
    "消耗备用体力": "Backup Stamina",
    "炎之回廊": "Caverns of Fire",
    "冰之回廊": "Caverns of Ice",
    "雷之回廊": "Caverns of Thunder",
    "光之回廊": "Caverns of Light",
    "暗之回廊": "Caverns of Darkness",
    "黄金跳虫巢穴": "Gold Skitterer Hive",
    "雷鸣之庭": "Garden of Thunderstrikes",
    "无尽模式": "ENDLESS",
    # boss names (CN -> EN core name shown on select screen)
    "深渊重锤": "Abyssal Crusher",
    "钻石眼魔": "Chrysalis",
    "针嘴鸟": "Razorwing",
    "群山重锤": "Alloy Crusher",
    "冰雹马": "Hail Gorgon",
    "石柱像T": "Pyle Golem T",
    "坚甲皓珠": "Gyrevault",
    "掩面死神O": "Veiled Charon O",
    "阿拉克尼巨蛛A": "Arachne A",
    "异度监测之眼R": "Exo Observer R", "异度监测之眼B": "Exo Observer B",
    "异度监测之眼Y": "Exo Observer Y", "异度监测之眼W": "Exo Observer W",
    "异度监测之眼P": "Exo Observer P",
    "空无R": "Nihil Rectus R", "空无B": "Nihil Rectus B", "空无Y": "Nihil Rectus Y",
    "空无W": "Nihil Rectus W", "空无P": "Nihil Rectus P",
    "阿蒙之门R": "Amon R", "阿蒙之门B": "Amon B", "阿蒙之门Y": "Amon Y",
    "阿蒙之门W": "Amon W", "阿蒙之门P": "Amon P",
    # Arts Battle stage titles (EN arcadestage.title: 'NORMAL [31-A] BATTLE' pattern)
    r"\[31A\]普通": r"NORMAL \[31-A\] BATTLE", r"\[31A\]困难": r"HARD \[31-A\] BATTLE",
    r"\[31B\]普通": r"NORMAL \[31-B\] BATTLE", r"\[31B\]困难": r"HARD \[31-B\] BATTLE",
    r"\[31C\]普通": r"NORMAL \[31-C\] BATTLE", r"\[31C\]困难": r"HARD \[31-C\] BATTLE",
    r"\[31D\]普通": r"NORMAL \[31-D\] BATTLE", r"\[31D\]困难": r"HARD \[31-D\] BATTLE",
    r"\[31E\]普通": r"NORMAL \[31-E\] BATTLE", r"\[31E\]困难": r"HARD \[31-E\] BATTLE",
    r"\[31F\]普通": r"NORMAL \[31-F\] BATTLE", r"\[31F\]困难": r"HARD \[31-F\] BATTLE",
    r"\[31X\]普通": r"NORMAL \[31-X\] BATTLE", r"\[31X\]困难": r"HARD \[31-X\] BATTLE",
    r"\[MIX\]困难": r"\[MIX\]",
}

# interface.json GUI label replacements (task/option/case `name` fields)
LABEL_MAP = {
    "启动游戏": "Start Game", "回到主页": "Back to Home",
    "棱镜战": "Prism Battle", "宝石棱镜战": "Jewel Prism Battle", "光球BOSS": "Orb Boss",
    "当期活动棱镜战": "Event Prism Battle", "精选活动棱镜战": "Featured Event Prism Battle",
    "强化回廊扫荡": "Caverns of Cultivation Sweep", "宝珠迷宫扫荡": "Oubliette of Tears Sweep",
    "圣环之庭扫荡": "Gardens of Sacred Rings Sweep",
    "每日免费扭蛋": "Daily Free Recruitment", "领取每周免费礼包": "Claim Weekly Free Gift",
    "领取礼物": "Claim Gifts", "领取任务奖励": "Claim Mission Rewards",
    "领取激励任务奖励": "Claim Reward Mission Rewards", "时之修炼场": "Hyperbolic Time Arena",
    "剧情迷宫挂机": "Story Maze Farming", "竞技场挂机": "Arena Training Farming",
    "技术模拟战": "Arts Battles", "退出游戏(安卓端)": "Exit Game (Android)",
    "退出游戏(PC端)": "Exit Game (PC)",
    "棱镜战boss": "Prism Battle Boss", "宝石棱镜战boss": "Jewel Prism Battle Boss",
    "光球boss": "Orb Boss", "光球boss难度": "Orb Boss Level", "消耗数量": "Runs",
    "选择队伍": "Squad", "选择剧情迷宫": "Story Maze Stage", "消耗体力/入场券": "Stamina / Ticket",
    "第几个精选活动": "Featured Event Index", "选择技术模拟战关卡": "Arts Battle Stage",
    "选择强化回廊关卡": "Cavern", "选择圣环之庭关卡": "Garden", "是否跳过战斗": "Skip Battle",
    "清空剩余体力": "Use All Remaining Stamina", "体力石": "Stamina Stone", "入场券": "Ticket",
    "备用体力": "Backup Stamina", "主线第二章Day25 4:00": "Main Story Chapter 2 Day 25 4:00",
    "无尽模式": "ENDLESS",
    "炎之回廊": "Caverns of Fire", "冰之回廊": "Caverns of Ice", "雷之回廊": "Caverns of Thunder",
    "光之回廊": "Caverns of Light", "暗之回廊": "Caverns of Darkness",
    "黄金跳虫巢穴": "Gold Skitterer Hive", "雷鸣之庭": "Garden of Thunderstrikes",
    "31A 普通": "31-A NORMAL", "31A 困难": "31-A HARD", "31B 普通": "31-B NORMAL",
    "31B 困难": "31-B HARD", "31C 普通": "31-C NORMAL", "31C 困难": "31-C HARD",
    "31D 普通": "31-D NORMAL", "31D 困难": "31-D HARD", "31E 普通": "31-E NORMAL",
    "31E 困难": "31-E HARD", "31F 普通": "31-F NORMAL", "31F 困难": "31-F HARD",
    "31X 普通": "31-X NORMAL", "31X 困难": "31-X HARD", "MIX 困难": "MIX HARD",
    "模拟器": "Emulator (ADB)", "PC端": "PC", "Bilibili服": "Bilibili (CN)",
    "体力(不足时使用体力石)": "Stamina (use stone if insufficient)",
    "体力(不足时使用备用体力)": "Stamina (use backup if insufficient)",
}
# substring boss-name replacements for compound case labels (e.g. orb-type prefixes)
BOSS_SUBS = [
    ("异度监测之眼", "Exo Observer"), ("阿蒙之门", "Amon"), ("空无", "Nihil Rectus"),
    ("深渊重锤", "Abyssal Crusher"), ("钻石眼魔", "Chrysalis"), ("针嘴鸟", "Razorwing"),
    ("群山重锤", "Alloy Crusher"), ("冰雹马", "Hail Gorgon"), ("石柱像T", "Pyle Golem T"),
    ("坚甲皓珠", "Gyrevault"), ("掩面死神O", "Veiled Charon O"), ("阿拉克尼巨蛛A", "Arachne A"),
    # orb-type case-label prefixes (GUI cosmetics only; EN category names unverified)
    ("暴击光球", "Crit Orb"), ("复活光球", "Revival Orb"), ("驱动光球", "Drive Orb"),
    ("强攻光球", "Attack Orb"), ("集中光球", "Focus Orb"), ("填充光球", "Fill Orb"),
    ("软化光球", "Soften Orb"), ("防护光球", "Guard Orb"), ("治愈光球", "Heal Orb"),
    ("衰灭光球", "Decay Orb"),
]
def cn_boss_subs_needed(s):
    return any(cn in s for cn, _ in BOSS_SUBS)

def apply_boss_subs(s):
    for cn, en in BOSS_SUBS:
        s = s.replace(cn, en)
    return s

# boss case labels reuse IFACE_EXPECTED boss core names
for _cn, _en in IFACE_EXPECTED.items():
    if isinstance(_en, str) and _cn not in LABEL_MAP and not _cn.startswith("\\"):
        LABEL_MAP[_cn] = _en

def build_pipelines():
    EN_PIPE.mkdir(parents=True, exist_ok=True)
    changed = 0
    for pf in sorted(SRC_PIPE.glob("*.json")):
        data = json.loads(pf.read_text(encoding="utf-8"))
        for node_name, patch in NODE_PATCHES.get(pf.name, {}).items():
            if node_name not in data:
                raise SystemExit(f"patch target missing: {pf.name}:{node_name}")
            for k, v in patch.items():
                if v is None:
                    data[node_name].pop(k, None)
                else:
                    data[node_name][k] = v
            changed += 1
        for node_name, node in EXTRA_NODES.get(pf.name, {}).items():
            if node_name in data:
                raise SystemExit(f"extra node collides with CN node: {pf.name}:{node_name}")
            data[node_name] = node
            changed += 1
        # en PP-OCR rec has no space glyph: normalize nospace->spaced via `replace`
        # (same mechanism CN pipeline uses for "AUTO OFF"). Skip regex-y expecteds.
        for node_name, node in data.items():
            if not isinstance(node, dict) or node.get("recognition") != "OCR":
                continue
            exp = node.get("expected", [])
            if isinstance(exp, str):
                exp = [exp]
            pairs = []
            existing = node.get("replace") or []
            existing_froms = set()
            if existing and isinstance(existing[0], list):
                existing_froms = {p[0] for p in existing if isinstance(p, list) and p}
            elif existing and all(isinstance(x, str) for x in existing) and len(existing) >= 2:
                existing_froms = set(existing[0::2])
            for e in exp:
                if isinstance(e, str) and " " in e and not any(c in e for c in r"\[]().*+?^$|{}"):
                    nospace = e.replace(" ", "")
                    if nospace not in existing_froms:
                        pairs.append([nospace, e])
            # interface-override-driven expecteds (boss names etc.) per node
            for e in EXTRA_REPLACE.get(node_name, []):
                nospace = e.replace(" ", "")
                if nospace not in existing_froms and [nospace, e] not in pairs:
                    pairs.append([nospace, e])
            if pairs:
                if existing and isinstance(existing[0], list):
                    node["replace"] = existing + pairs
                elif not existing:
                    node["replace"] = pairs
        (EN_PIPE / pf.name).write_text(json.dumps(data, ensure_ascii=False, indent=4) + "\n", encoding="utf-8")
    print(f"pipelines: {changed} node patches applied (+space-normalization replace pairs)")

def build_images_and_model():
    EN_IMG.mkdir(parents=True, exist_ok=True)
    n = 0
    for img in SRC_IMG.iterdir():
        if img.is_file():
            shutil.copy2(img, EN_IMG / img.name)
            n += 1
    EN_MODEL.mkdir(parents=True, exist_ok=True)
    (EN_ROOT / "model" / ".gitignore").write_text("ocr\n", encoding="utf-8")
    shutil.copy2(COMMON / "zh_cn" / "det.onnx", EN_MODEL / "det.onnx")
    shutil.copy2(COMMON / "en_us" / "rec.onnx", EN_MODEL / "rec.onnx")
    shutil.copy2(COMMON / "en_us" / "keys.txt", EN_MODEL / "keys.txt")
    print(f"images copied: {n}; EN OCR model set -> {EN_MODEL} (det=zh_cn, rec/keys=en_us)")

def patch_interface():
    p = ROOT / "assets" / "interface.json"
    iface = json.loads(p.read_text(encoding="utf-8"))
    # EN resource entry layered over CN base
    res = iface.get("resource", [])
    if not any(isinstance(r, dict) and "resource_en" in json.dumps(r) for r in res):
        res.append({"name": "English (Global)", "path": ["{PROJECT_DIR}/resource", "{PROJECT_DIR}/resource_en"]})
        iface["resource"] = res
    stats = {"expected": 0, "labels": 0}
    def walk(v):
        if isinstance(v, dict):
            for k, x in list(v.items()):
                if k == "expected":
                    if isinstance(x, str) and x in IFACE_EXPECTED:
                        v[k] = IFACE_EXPECTED[x]; stats["expected"] += 1
                    elif isinstance(x, list):
                        v[k] = [IFACE_EXPECTED.get(i, i) if isinstance(i, str) else i for i in x]
                        stats["expected"] += sum(1 for i in x if isinstance(i, str) and i in IFACE_EXPECTED)
                elif k == "name" and isinstance(x, str) and x in LABEL_MAP:
                    v[k] = LABEL_MAP[x]; stats["labels"] += 1
                elif k == "name" and isinstance(x, str) and cn_boss_subs_needed(x):
                    v[k] = apply_boss_subs(x); stats["labels"] += 1
                else:
                    walk(x)
        elif isinstance(v, list):
            for i in v:
                walk(i)
    walk(iface)
    # translate task descriptions (exact-name assignments + shared substrings)
    TEAM_NOTE_CN = "队伍名称需包含队伍序号(01-20),小于10的队伍序号需带前导0。如:03时之修炼场,12宝石棱镜战。"
    TEAM_NOTE_EN = ("Squad names must contain the squad number (01-20); numbers under 10 need a "
                    "leading zero. E.g. 03 Hyperbolic Time Arena, 12 Jewel Prism Battle.")
    DESC_EXACT = {
        "Start Game": "Start the game (if not already running).\nNote: PC HBR cannot be started by "
                      "this task. To auto-start PC HBR, configure it in Settings > Startup Settings.",
        "Back to Home": "Must return to the home screen after starting the game before other tasks can run normally.",
        "Daily Free Recruitment": "Set this to no less than the number of recruitment pools that currently "
                                  "have free pulls. E.g. if 2 pools have free pulls, set at least 2.",
        "Story Maze Farming": "Farm the story maze for solution drops or skill-level training.",
    }
    for t in iface.get("task", []):
        d = t.get("description")
        if isinstance(d, str) and d:
            d = d.replace("目前仅支持扫荡B46-B50。\n", "Currently only supports sweeping L46-L50.\n")
            d = d.replace("目前仅会选择已解锁的最高难度(最新进度为特别训练II)。\n",
                          "Currently selects the highest unlocked difficulty (latest progress: Special Training II).\n")
            d = d.replace(TEAM_NOTE_CN, TEAM_NOTE_EN)
            t["description"] = DESC_EXACT.get(t.get("name"), d)
    # option dict keys are label-like too (referenced by task option lists by name)
    opt = iface.get("option", {})
    new_opt = {}
    for k, v in opt.items():
        new_k = LABEL_MAP.get(k, k)
        if new_k != k:
            stats["labels"] += 1
            # task "option" lists reference options by original key; rename there too
        new_opt[new_k] = v
    iface["option"] = new_opt
    for t in iface.get("task", []):
        if isinstance(t.get("option"), list):
            t["option"] = [LABEL_MAP.get(o, o) for o in t["option"]]
    p.write_text(json.dumps(iface, ensure_ascii=False, indent=4) + "\n", encoding="utf-8")
    print(f"interface.json patched: {stats}")

def write_mapping_doc():
    lines = ["# CN -> EN string mapping (EN overlay)", "",
             "Evidence sources: UI = client's LoadLocalizeTextConfig.asset.json (extracted via hbrip from the local EN install);",
             "M = MasterLocalize.json label; C = candidate, UNVERIFIED against the live EN UI (needs screenshot/debug loop).", "",
             "## Pipeline node patches", ""]
    for fname, nodes in NODE_PATCHES.items():
        for node, patch in nodes.items():
            if "expected" in patch and patch["expected"]:
                lines.append(f"- `{fname}:{node}` -> {patch['expected']}")
    lines += ["", "## interface.json overrides", ""]
    for cn, en in IFACE_EXPECTED.items():
        lines.append(f"- `{cn}` -> `{en}`")
    lines += ["", "## Known-unverified (Phase 4 debug loop must confirm on live EN client)", "",
              "- Stage-type tabs: Prism Battle / Jewel Prism Battle / Orb Boss / Garden of Memories (废域)",
              "- Mission tabs: Total/Cumulative (累计）, Limited-Time tab name; Pass tab (通行证）",
              "- AP dialogs: AtConfirmConsumeRate title, ConsumeAPStones / ApNotEnough wording",
              "- Auto-sweep buttons: EndAutoSweep / AutoSweepButton wording",
              "- Arts Battles stage list format (`NORMAL [31-A] BATTLE` pattern) and MIX stage",
              "- Event status text (Open/Now Open), Featured tab, Event Prism Battle entry",
              "- Baseball node (SkipBaseball), ClickScreen second alternative, Challenge button",
              "- Template-retained nodes: AtHomepage/AtHomePage2, TopLevel crops, TimeTrainingArena icon, Consume* icons",
              "- EN boss names on select screens (core name without [Vision] prefix assumed)",
              "",
              "## EN layout changes (verified on the live client, 2026-12-15)", "",
              "- Gift has no hub button on EN: it hangs off the Menu dial (Menu -> Gift -> Gift Box).",
              "  `Gift` now opens the Menu and the EN-only `GiftMenu` node takes the dial entry.",
              "  Dial coordinates (icon ~659,408 / label ~684,468) were mapped from a live capture",
              "  and cross-checked against ExitMenu's ROI, but the click itself is still unclicked.",
              "- Gift Box `Claim All` is grey with nothing to claim and OCR still reads it, so `GetGift`",
              "  is an And with a saturation gate: enabled pill S 125-140 (CN template), disabled S 38-51",
              "  (live frame). Only the disabled side has been observed on EN; the enabled side assumes",
              "  the EN pill keeps the CN pink.",
              "",
              "## EN dialogue (story) UI, 2026-12-15", "",
              "- There is no \"Tap screen to proceed\" hint on EN: the whole dialogue area is tappable,",
              "  so `ClickScreen` cannot match and the bot cannot dismiss a single line. Not fixable",
              "  by re-stringing; it needs a different marker (the top-right cluster) plus a fixed",
              "  click target, and that must be tried on a throwaway scene, never mid-story.",
              "- `SkipStory` does recognise on EN: its CN template matches the `>|` button at",
              "  (1105,46,52,49). Whether clicking it completes the skip is untested (destructive).",
              "- Cluster coordinates in 1280x720: `<` 957,69 | pause 1035,69 | `>|` 1123,69 | `>>` 1226,69."]
    out = ROOT / "docs" / "en-adaptation" / "string-mapping.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {out}")

if __name__ == "__main__":
    build_pipelines()
    build_images_and_model()
    patch_interface()
    write_mapping_doc()
    print("EN overlay built: assets/resource_en + EN interface.json")
