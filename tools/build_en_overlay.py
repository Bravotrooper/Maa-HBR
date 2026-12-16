"""Build the EN (Global) resource overlay for Maa-HBR.

Copies assets/resource/pipeline/*.json to assets/resource_en/pipeline/*.json
applying EN node patches, copies images, installs the en_us PPOCR model set
(det=zh_cn, rec=en_us per MaaCommonAssets README), generates assets/interface.json
with two server settings (Bilibili: original upstream tasks/options from
assets/interface_cn.json; Global: EN tasks/options, each set filtered by its
resource), and writes docs/en-adaptation/string-mapping.md documenting every
CN->EN decision.

CN pipelines under assets/resource/ and assets/interface_cn.json are never
modified. Run from repo root: python tools/build_en_overlay.py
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
        # CN detects the homepage with templates of its day-panel/left area,
        # which do not exist on the EN layout. The hub has two EN variants: the
        # early Chapter 1 Day 4 hub (no HOME button, Extras bottom-right) and
        # the later hub (HOME bottom-right). Both carry the bottom-left Menu
        # button, and the Menu dial itself does not read "Menu", so key on that.
        # With its idle dialogue up the hub hides the whole bottom bar and only
        # the cat's "???" name tag at 84,453 is readable, so accept that too;
        # AtHomepage -> SkipHomepageDialogue then dismisses the line. (The story
        # dungeon also has a bottom-left Menu, which cannot be told apart from
        # the early hub by any marker that survives both layouts; there Maa
        # reporting "home" is harmless because the dungeon only ever hands back
        # to the hub.)
        "AtHomepage": {
            "recognition": "Or",
            "roi": None,
            "expected": None,
            "any_of": [
                {"recognition": "OCR", "roi": [40, 600, 140, 100], "expected": ["Menu"]},
                {"recognition": "OCR", "roi": [40, 430, 300, 60], "expected": ["\\?\\?\\?"]},
            ],
        },
        # EndHomepage was the terminal state (homepage with the idle dialogue
        # dismissed) via a CN template crop; it never matches the EN layout, so
        # AtHomepage retried until recognition_timeout. Same EN marker instead.
        "EndHomepage": {"recognition": "OCR", "roi": [40, 600, 140, 100], "expected": ["Menu"], "template": None, "threshold": None},
        # CN clicks a template crop of the homepage dialogue box. EN keeps that
        # overlay transparent to OCR except the name tag, which reads "???" for
        # the idle cat (verified live 2026-12-15 on h3.png); a click anywhere
        # advances the line.
        "SkipHomepageDialogue": {"recognition": "OCR", "roi": [40, 430, 300, 60],
                                 "expected": ["\\?\\?\\?"], "template": None,
                                 "threshold": None},
        "HomepageButton": {"expected": ["HOME"]},
        "ClickScreen": {"expected": ["Tap screen to proceed", "Tap to Start"]},
        "Menu": {"expected": ["Menu"]},
        "UnitButton": {"expected": ["Squads"]},
        "ExitMenu": {"expected": ["Squads", "Character", "Memorias", "Inventory"]},
        "Cancel": {"expected": ["Cancel"]},
        # EN confirmation dialogs say "Confirm" where CN says OK (verified live
        # 2026-12-15 on "Resume play from Chapter 1, Day 6?" and "Return to the
        # Home screen?"). Every [JumpBack]OK in the CN chains means "accept the
        # dialog in front of me", so both words belong here.
        "OK": {"expected": ["OK", "Confirm"]},
        "SkipTimeLimitShop": {"expected": ["Limited-Time Shop", "Limited Shop", "Shop"]},
        "SkipBaseball": {"expected": ["Bunt", "Hit and Run"]},
        "GetCommonReward": {"expected": ["Claim"]},
    },
    "Gift.json": {
        # The EN early-game hub bottom bar carries Gift at ~(276,636), inside
        # CN's roi [207,557,178,163], so CN's node works unchanged. (The other
        # hub variant capture has no Gift label there, so it just won't match.)
        "Gift": {"expected": ["Gift"]},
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
        # The hub bottom-bar Recruit label sits at y630 on one hub layout and
        # y657 on the other; the CN roi starts at y644 and is 53 px wide, so it
        # missed the first outright and clipped the second to "Recrui". Two OCrs
        # cover both, and neither reads a matching word on the Recruit landing
        # screen (its bottom tabs crop as "nt"/"nent").
        # The game opens the anniversary "Daily Free Ten-Roll Recruitment" banner
        # by itself on login when a free pull is waiting, so the entry must also
        # fire on that screen's "Recruit" title (reads "Rec" in this roi; a
        # click on the title itself is a no-op) and AtLottery then takes over.
        "Lottery": {
            "recognition": "Or",
            "any_of": [
                {"recognition": "OCR", "roi": [130, 620, 120, 42],
                 "expected": ["Recruit", "Recrui"]},
                {"recognition": "OCR", "roi": [150, 644, 80, 40],
                 "expected": ["Recruit", "Recrui"]},
                {"recognition": "OCR", "roi": [40, 0, 300, 140],
                 "expected": ["Recruit", "Rec"]},
                # With the idle cat dialogue up the hub hides the bottom bar;
                # clicking its "???" name tag dismisses the line (as in
                # AtHomepage/SkipHomepageDialogue), then the Recruit label shows.
                {"recognition": "OCR", "roi": [40, 430, 300, 60],
                 "expected": ["\\?\\?\\?"]},
            ],
            "roi": None,
            "expected": None,
        },
        # The Recruit landing screen keeps its "Recruit" title at y16 on the
        # banner view and shifts it to y29 only while the tab strip is drawn, so
        # the CN roi (86,7,112,74) clips it to "Rec" there. The wider roi holds
        # both, and the same roi on the hub only sees the clock ("Rank", "3").
        # The anniversary "Daily Free Ten-Roll Recruitment" banner opens on the
        # same layout with a free pull; in this roi the title only reads "Rec".
        # Read "Rec" rather than widening the roi (widening makes the landing
        # screens read "Recrui" and fail).
        "AtLottery": {"expected": ["Recruit", "Recruitment", "Rec"], "roi": [40, 0, 300, 140]},
        # EN bottom-left tab strip reads "Ordinary Recruitment" / "Ticket
        # Recruitment" instead of a single 扭蛋 label.
        "AtLottery1": {"expected": ["Recruitment"], "roi": [20, 665, 400, 40]},
        # The 2nd Anniversary "Daily Free Ten-Roll Recruitment" banner (a
        # carousel slide, resets daily at 0:00 UTC-7) keeps the "Free once per
        # day!" label after the pull is used, only greying the button out, so
        # matching that label clicked a dead button forever. Match the
        # availability line instead ("N free recruitment(s) available"): only a
        # nonzero count means the pull works. Spaces are optional because the
        # rec model drops them ("Ofreerecruitment(s)available" for zero).
        "FreeLottery": {"recognition": "OCR", "roi": [820, 360, 260, 50],
                        "expected": "(?<!\\d)[1-9]\\d* *free *recruit",
                        "target": [700, 405, 380, 70],
                        "template": None, "threshold": None,
                        "next": ["ConfirmLottery", "FreeLottery", "[JumpBack]OK"]},
        "FreeLotteryTag": {"expected": "(?<!\\d)[1-9]\\d* *free *recruit",
                           "roi": [820, 360, 260, 50],
                           "target": [700, 405, 380, 70]},
        # CN uses this to nudge a 3-step banner's pity counter. EN has no such
        # counter, so the same node reads the pull-button row instead: a banner
        # with pull buttons and no free pull means nothing to claim here, so
        # press back out to the hub rather than time the task out on Recruit.
        "TraverseLottery": {"recognition": "OCR", "roi": [720, 435, 430, 45],
                            "expected": "Recruit x", "action": "Click",
                            "target": [10, 10, 70, 70],
                            "next": ["AtHomepage", "[JumpBack]GoBack"]},
        "ConfirmLottery": {"expected": ["Recruit x 10", "Recruit x10", "Recruit x 1"], "roi": [600, 480, 560, 180]},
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
        # EN has no aggregate "Reward Missions" screen (the string does not exist
        # in the EN client; the Missions screen only has Daily/Weekly/Milestones/
        # Challenges/Event/Limited Time tabs). The reward task therefore lands on
        # the Missions screen itself: match its title, then GetReward1 claims the
        # visible tab ("Claim All"). EN's per-tab claim means one tab per run.
        "EnterRewardMission": {"expected": ["Reward Missions", "Bonus Missions", "Incentive Missions", "Missions"]},
        "GetReward1": {"recognition": "OCR", "expected": ["Claim", "Receive"], "template": None},
    },
    "Battle.json": {
        # EN hubs show the entry as a "Main Scenario / Chapter N / Day N" card
        # bottom-centre (OCR splits it into "Main" + "Scenario" at 536,563 and
        # 577,559) instead of CN's "Main Story" label. Clicking the card opens
        # the radial menu, whose header also reads "Main Scenario" (528,555).
        # The dimmed card behind the radial crops as "MainScenarie" (verified
        # live 2026-12-15), so "Scenari" is in the list too.
        "MainStory": {"expected": ["Story", "Main Story", "Scenario", "Scenari"],
                      "roi": [481, 530, 240, 115]},
        # CN 强化/养成 is the hub's bottom-right button; EN labels it
        # "Power Training" (828,656) and keeps the same label, pink-highlighted,
        # on the ring menu it opens (verified live 2026-12-16). The roi stops
        # short of "Battles" next to it. With the idle cat dialogue up the hub
        # hides the whole bottom bar and only its "???" name tag (84,453) reads;
        # a click on the tag dismisses the line, so the next run sees the label.
        "StrengthenAndCultivate": {
            "recognition": "Or",
            "any_of": [
                {"recognition": "OCR", "roi": [800, 640, 160, 50],
                 "expected": ["Power Training", "Enhance"],
                 "replace": [["PowerTraining", "Power Training"]]},
                {"recognition": "OCR", "roi": [40, 430, 300, 60],
                 "expected": ["\\?\\?\\?"]},
            ],
            "roi": None,
            "expected": None,
        },
        "Event": {"expected": ["Event"]},
        "SelectEvent": {"expected": ["Open", "Now Open", "Available"]},
        "EnterEventPrismBattle": {"expected": ["Event Prism Battle"]},
        "SelectOrbBossType": {"expected": ["Orb Boss", "OrbBoss"]},
        "SelectBoss": {"replace": None},
        "SelectDungeonType": {"expected": ["Caverns of Cultivation", "Cultivation"]},
        "SelectDungeonLevel": {"expected": ["Caverns of Fire"]},
        # EN titles the arena training stage list "Basic Training" (top-left,
        # capture 21-22); the CN label "Arena Training" did not match it, so
        # Arena Training Farming stalled before clicking Sortie.
        "ArenaTraining": {"expected": ["Basic Training", "Arena Training"]},
        "StartFight": {"expected": ["Fight", "Squad Formation", "Challenge"]},
        "AtConfirmConsumeRate": {"expected": ["Reward", "Rate"]},
        # EN "Recover Life Point(s)" modal: button "Use Lifestones" (CN
        # "消耗体力石"), drawn grey while Life Points to Restore is 0. Disabled
        # buttons have zero S>=100 pixels; enabled pills are pink (Claim All
        # S~133), so gate on saturation like Gift/GetReward.
        "ConsumeAPStones": {
            "recognition": "And",
            "action": "Click",
            "template": None,
            "expected": None,
            "all_of": [
                {"recognition": "OCR", "expected": ["Use Lifestones"],
                 "roi": [810, 565, 320, 85]},
                {"recognition": "ColorMatch", "method": 40,
                 "roi": [810, 565, 320, 85],
                 "lower": [0, 100, 100], "upper": [179, 255, 255],
                 "count": 400},
            ],
            "box_index": 0,
            "next": ["APOK"],
        },
        "ApNotEnough": {"expected": ["Insufficient Stamina", "Not Enough Stamina", "Out of Stamina"]},
        "Sally": {"expected": ["Sortie"]},
        "EndFight": {"expected": ["Battle Result", "Rewards"]},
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

# space-normalization pairs for nodes whose expected comes from interface overrides
EXTRA_REPLACE = {
    "SelectBoss": ["Abyssal Crusher", "Alloy Crusher", "Hail Gorgon", "Pyle Golem T", "Veiled Charon O"],
    "SelectOrbBoss": [f"Exo Observer {c}" for c in "RBYWP"] + [f"Nihil Rectus {c}" for c in "RBYWP"] + [f"Amon {c}" for c in "RBYWP"],
    "SelectStageType": ["Prism Battle", "Jewel Prism Battle", "Garden of Memories", "Hyperbolic Time Arena",
                        "Relive Memories"],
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
    # CN 竞技场 = EN Arena (the arena training mode); "Hyperbolic Time Arena"
    # is CN 时之修炼场, a different mode. Mapping 竞技场 to Hyperbolic Time
    # Arena sent Arena Training Farming's SelectStageType at the wrong entry.
    "竞技场": "Arena",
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

# Chains that can open a story scene. Once a scene has been watched the EN
# client drops the "Tap screen to proceed" hint, so the text-keyed ClickScreen
# fallback misses and the chain sits on the dialogue box until it times out.
# Click is CN's blind click at (475,320); appended to these nodes' `next` as the
# last fallback (verified live 2026-12-15: a click on the dialogue advances it).
STORY_CLICK_CHAINS = {
    "Dungeon.json": ["SelectTime", "MainStoryDungeon", "NextTimePeriod",
                     "RunRight", "RunLeft"],
    "Battle.json": ["StartBattle", "Sally"],
}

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
        for node_name in STORY_CLICK_CHAINS.get(pf.name, []):
            if node_name not in data:
                raise SystemExit(f"story click target missing: {pf.name}:{node_name}")
            nxt = data[node_name].get("next")
            if isinstance(nxt, str):
                nxt = [nxt]
            nxt = (nxt or []) + ["[JumpBack]Click"]
            if nxt != data[node_name].get("next"):
                data[node_name]["next"] = nxt
                changed += 1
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
    """Write assets/interface.json with two complete server settings.

    `assets/interface_cn.json` is the untouched upstream interface (Bilibili).
    The output keeps those tasks/options verbatim and appends a translated
    Global copy of every task/option. Each set carries a `resource` filter, so
    selecting "Bilibili (CN)" shows only the original Chinese tasks against the
    CN pipeline, and selecting "Global" shows only the EN tasks against the
    resource + resource_en overlay.
    """
    p = ROOT / "assets" / "interface.json"
    base = ROOT / "assets" / "interface_cn.json"
    cn = json.loads(base.read_text(encoding="utf-8"))
    en = json.loads(json.dumps(cn, ensure_ascii=False))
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
    walk(en)
    # option dict keys are label-like too (referenced by task option lists by name)
    opt = en.get("option", {})
    new_opt = {}
    for k, v in opt.items():
        new_k = LABEL_MAP.get(k, k)
        if new_k != k:
            stats["labels"] += 1
        new_opt[new_k] = v
    en["option"] = new_opt
    for t in en.get("task", []):
        if isinstance(t.get("option"), list):
            t["option"] = [LABEL_MAP.get(o, o) for o in t["option"]]
    # EN-specific option overrides that depend on a concrete EN screen.
    for t in en.get("task", []):
        if t.get("name") == "Arena Training Farming":
            stage = t.get("pipeline_override", {}).get("SelectStageType")
            if isinstance(stage, dict):
                stage["expected"] = "Arena"
    for case in en.get("option", {}).get("Stamina / Ticket", {}).get("cases", []):
        if case.get("name") == "Stamina (use backup if insufficient)":
            case["pipeline_override"]["ConsumeAPStones"] = {"all_of": [
                {"recognition": "OCR", "expected": ["Use Reserve Life Points"],
                 "roi": [480, 565, 340, 85]},
                {"recognition": "ColorMatch", "method": 40,
                 "roi": [480, 565, 340, 85],
                 "lower": [0, 100, 100], "upper": [179, 255, 255],
                 "count": 400},
            ]}
    for case in en.get("option", {}).get("Story Maze Stage", {}).get("cases", []):
        stage = case.get("pipeline_override", {}).get("SelectStageType")
        if isinstance(stage, dict) and stage.get("expected") == "Flashback":
            # EN opens a radial menu from the hub card; past story lives under
            # "Relive Memories", not a "Flashback" tab.
            stage["expected"] = "Relive Memories"
    for case in en.get("option", {}).get("Squad", {}).get("cases", []):
        n = case.get("name", "")
        if not n.isdigit():
            continue
        # EN names squads "Squad N" by default; CN names carry the number with a
        # leading zero ("01"). Accept both, but never read 1 out of 10-19, nor
        # out of an OCR-split "Squad 1 6".
        pat = f"(?<!\\d)(?:Squad )?0?{int(n)}(?!\\d)(?! \\d)"
        for node in ("HasSelectedUnit", "SelectUnit", "HasSelectedArtsBattleUnit"):
            ov = case.get("pipeline_override", {}).get(node)
            if isinstance(ov, dict):
                ov["expected"] = pat
    # translate task descriptions (exact-name assignments + shared substrings)
    TEAM_NOTE_CN = "队伍名称需包含队伍序号(01-20),小于10的队伍序号需带前导0。如:03时之修炼场,12宝石棱镜战。"
    TEAM_NOTE_EN = ("Squad names only need to contain the squad number: EN's default "
                    "`Squad 1` works, as does a CN-style `01`. E.g. 03 Hyperbolic Time Arena, "
                    "12 Jewel Prism Battle.")
    DESC_EXACT = {
        "Start Game": "Start the game (if not already running).\nNote: PC HBR cannot be started by "
                      "this task. To auto-start PC HBR, configure it in Settings > Startup Settings.",
        "Back to Home": "Must return to the home screen after starting the game before other tasks can run normally.",
        "Daily Free Recruitment": "Set this to no less than the number of recruitment pools that currently "
                                  "have free pulls. E.g. if 2 pools have free pulls, set at least 2.",
        "Story Maze Farming": "Farm the story maze for solution drops or skill-level training.",
    }
    for t in en.get("task", []):
        d = t.get("description")
        if isinstance(d, str) and d:
            d = d.replace("目前仅支持扫荡B46-B50。\n", "Currently only supports sweeping L46-L50.\n")
            d = d.replace("目前仅会选择已解锁的最高难度(最新进度为特别训练II)。\n",
                          "Currently selects the highest unlocked difficulty (latest progress: Special Training II).\n")
            d = d.replace(TEAM_NOTE_CN, TEAM_NOTE_EN)
            t["description"] = DESC_EXACT.get(t.get("name"), d)
    # Two server settings: Bilibili keeps the original upstream interface and
    # CN pipeline; Global gets the EN tasks/options over resource + resource_en.
    bili_res, global_res = "Bilibili (CN)", "Global"
    overlap = (set(cn["option"]) & set(en["option"])) | ({t["name"] for t in cn["task"]} & {t["name"] for t in en["task"]})
    assert not overlap, f"CN/EN interface keys collide: {sorted(overlap)}"
    for t in cn["task"]:
        t["resource"] = [bili_res]
    for o in cn["option"].values():
        o["resource"] = [bili_res]
    for t in en["task"]:
        t["resource"] = [global_res]
    for o in en["option"].values():
        o["resource"] = [global_res]
    iface = dict(en)
    iface["resource"] = [
        {"name": bili_res, "label": "Bilibili (CN)", "path": ["{PROJECT_DIR}/resource"]},
        {"name": global_res, "label": "Global (EN)", "path": ["{PROJECT_DIR}/resource", "{PROJECT_DIR}/resource_en"]},
    ]
    iface["task"] = cn["task"] + en["task"]
    merged_opts = dict(cn["option"])
    merged_opts.update(en["option"])
    iface["option"] = merged_opts
    p.write_text(json.dumps(iface, ensure_ascii=False, indent=4) + "\n", encoding="utf-8")
    print(f"interface.json written: {len(cn['task'])} Bilibili tasks + {len(en['task'])} Global tasks; {stats}")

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
    lines += ["- `Story Maze Stage / SelectStageType` (option override): `Flashback` -> `Relive Memories` (EN radial menu)",
              "- `Stamina / Ticket / Stamina (use backup if insufficient)` (option override): `ConsumeAPStones` -> And gate on `Use Reserve Life Points`",
              "", "## Known-unverified (Phase 4 debug loop must confirm on live EN client)", "",
              "- Stage-type tabs: Prism Battle / Jewel Prism Battle / Orb Boss / Garden of Memories (废域)",
              "- Mission tabs: Total/Cumulative (累计) wording",
              "- AP dialogs: AtConfirmConsumeRate title, ApNotEnough wording; UseAPOrTickets/AddAP/ClearAP templates and the insufficient-stamina prompt shown before the Recover Life Point(s) modal",
              "- Story Maze after `Relive Memories`: SelectStory/PreviousStory/NextStory/SelectDay/SelectTime/SelectUnit on the EN past-story picker",
              "- Auto-sweep buttons: EndAutoSweep / AutoSweepButton wording",
              "- Arts Battles stage list format (`NORMAL [31-A] BATTLE` pattern) and MIX stage",
              "- Event status text (Open/Now Open), Featured tab, Event Prism Battle entry",
              "- Baseball node (SkipBaseball), ClickScreen second alternative, Challenge button",
              "- Battle tutorial tips: no ClickScreen string on the EN tip; dismissal unhandled",
              "- Template-retained nodes: AtHomePage2/TopLevel crops, TimeTrainingArena icon, Consume*/AddAp/ClearAp icons",
              "- EN boss names on select screens (core name without [Vision] prefix assumed)",
              "",
              "## EN layout changes (verified on the live client, 2026-12-15)", "",
              "- Hub variants: the early hub (Main Scenario Chapter 1 Day 4) shows the bottom bar",
              "  Menu 57,637 | Recruit 158,636 | Gift 276,636 | Missions 357,637, Battles 968,637,",
              "  Extras 1182,636, and no HOME button. The other hub variant shows Menu 90,658 |",
              "  Missions 280,655 with a HOME button bottom-right. AtHomepage/EndHomepage key on the",
              "  bottom-left `Menu` button (roi 40,600,140,100): both variants show it, the Menu dial",
              "  does not.",
              "- Gift: the CN node works unchanged on EN. Its roi [207,557,178,163] covers the early",
              "  hub's Gift button at 276,636; the other hub variant has no Gift label there, so the",
              "  node simply does not match on it. (The Menu dial also has a Gift entry, unused.)",
              "- Gift Box `Claim All`: OCR reads the label whether or not anything is claimable, so",
              "  `GetGift` is an And with a saturation gate. Live frames: enabled pill 8567 px with",
              "  S>=80 (CN template S 125-140); empty box 0 px (S 38-51, max 51). Both verified.",
              "- ClickScreen: EN has no \"Tap screen to proceed\" in dialogue (the whole box is",
              "  tappable), but the string DOES appear on the memoria/acquire overlay under",
              "  \"SS[...] Acquired\", so ClickScreen still handles reward popups and still cannot",
              "  dismiss a dialogue line.",
              "- SkipStory's CN template matches the EN dialogue `>|` button at (1105,46,52,49);",
              "  clicking it through is untested (destructive to story).",
              "- Dialogue cluster in 1280x720: `<` 957,69 | pause 1035,69 | `>|` 1123,69 | `>>` 1226,69;",
              "  the hub/Garden dialogue row has 8 buttons (back, cat/home, frame, log, gear, pause,",
              "  skip, fast-forward).",
              "- Missions, enabled Claim All (capture 20-59): Milestones tab selected, GetReward And",
              "  hits (OCR `C...` at 1034,601, ColorMatch count 10655). All tab nodes match as on",
              "  the disabled live frame; the capture is shifted ~15 px up so ConfirmAtDailyMission",
              "  (roi y=0) reads `Missior` there only because the title is cropped.",
              "- Main Scenario radial (capture 21-01): reached from the hub entry card. Hub card OCR",
              "  is `Main` (536,563) + `Scenario` (577,559); radial header is `Main Scenario`",
              "  (528,555), so MainStory's roi/expected cover both (clicks card at ~609,568).",
              "  Radial labels: Continue 518,432 (icon ~557,378); Socializations & Recollections",
              "  333,498; Relive Memories 609,498 (icon ~668,458); locked Latest Munitions Store",
              "  226,389 and Latest Free Time 160,498; GoBack hits the back arrow (34,9,50,55).",
              "  Story Maze Stage override now targets `Relive Memories` (was CN `Flashback`); the",
              "  base target_offset lands at ~660,462 = icon. Screen after clicking it unverified.",
              "  Base SelectStageType/SelectStory/SelectDay/SelectUnit without option overrides",
              "  still false-hit radial labels (hazard if used outside Story Maze Farming).",
              "- Recover Life Point(s) modal (capture 21-04): buttons Spend Quartz / Use Reserve",
              "  Life Points / Use Lifestones, grey (S<100, 0 px) when Life Points to Restore=0.",
              "  ConsumeAPStones is now And(OCR `Use Lifestones`, ColorMatch S>=100 count 400) on",
              "  roi [810,565,320,85]; Stamina/Ticket backup case uses the same gate on",
              "  `Use Reserve Life Points` roi [480,565,340,85]. ExitWindow's CN template hits",
              "  the modal X (1100,81,69,67). UseAPOrTickets/AddAP/ClearAP templates and",
              "  AtConfirmConsumeRate do not match this frame; HasSelectedUnit false-hits",
              "  `Usage History` at 303,99 (roi 256,58,833,61) on this modal.",
              "- Settings panel (capture 21-05): no pipeline node; ExitWindow hits its X",
              "  (1111,30,69,67).",
              "- Battle (captures 21-09 tutorial tip, 21-09_1 ready screen): Auto hits AUTO OFF",
              "  (208,23 / 220,24); IsAutoOn/Full/EndFight/Sally/ClickScreen/SkipStory/GiveUp all",
              "  miss. `Withdraw` is only the keyboard hint at (650,678), so GiveUp does not",
              "  take it. The tutorial tip has no ClickScreen string; dismissing it is unhandled.",
              "- Arena training stage list (capture 21-22): header `Basic Training` (105,3) with",
              "  clear count 2/5, rows Beginner Lv. 1/2/3 (Slash/Pierce/Crush), pink `Sortie`",
              "  button at (878,610). ArenaTraining now expects Basic Training / Arena Training;",
              "  Arena Training Farming's StartFight override (`Sortie`, roi 277,411,1000,265)",
              "  hits that button, and base Sally (`Sortie`) also hits it. SelectStageType for",
              "  that task is now `Arena` (was Hyperbolic Time Arena, a CN->EN mix-up: CN 竞技场",
              "  is Arena; Hyperbolic Time Arena is CN 时之修炼场). GoBack's CN arrow template",
              "  does NOT match this screen's back arrow. Base SelectStageType/SelectBoss/",
              "  SelectOrbBoss/SelectLevel (no expected) and HasSelectedUnit/SelectUnit/",
              "  HasSelectedArtsBattleUnit (no expected) false-hit here without their task/",
              "  option overrides; the Squad option now matches EN's default `Squad N` names as",
              "  well as CN-style `01` (so HasSelectedUnit no longer misses with Squad=1).",
              "  The screen after Sortie and the list containing the `Arena` entry are unseen.",
              ""]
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
