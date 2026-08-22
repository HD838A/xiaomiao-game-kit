#!/usr/bin/env python3
"""生成 README 使用的 160×128 小喵掌机游戏画面预览。"""

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "gallery"


def svg(title, accent, art, hint):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="160" height="128" viewBox="0 0 160 128">
<rect width="160" height="128" fill="#05050a"/>
<rect width="160" height="16" fill="#001f8f"/>
<text x="4" y="11" fill="#ffffff" font-family="monospace" font-size="8" font-weight="bold">{title}</text>
<text x="137" y="11" fill="{accent}" font-family="monospace" font-size="8">★</text>
{art}
<text x="4" y="124" fill="#00ffff" font-family="monospace" font-size="7">{hint}</text>
</svg>
'''


ART = {
    "snake": ("SNAKE", "#ffe000", '''
<rect x="15" y="25" width="130" height="82" fill="#071a18" stroke="#00e676"/>
<path d="M42 80h14v-14h14V52h14v14h14" fill="none" stroke="#00e676" stroke-width="6"/>
<circle cx="98" cy="66" r="3" fill="#ffffff"/><rect x="113" y="39" width="7" height="7" fill="#f80000"/>
<text x="8" y="25" fill="#ffe000" font-family="monospace" font-size="8">S:12</text>''', "ARROWS:MOVE B:EXIT"),
    "breakout": ("BREAKOUT", "#00ffff", '''
<rect x="0" y="18" width="20" height="7" fill="#f80000"/><rect x="21" y="18" width="20" height="7" fill="#fd8010"/><rect x="42" y="18" width="20" height="7" fill="#ffe000"/><rect x="63" y="18" width="20" height="7" fill="#00e676"/><rect x="84" y="18" width="20" height="7" fill="#f80000"/><rect x="105" y="18" width="20" height="7" fill="#fd8010"/><rect x="126" y="18" width="20" height="7" fill="#ffe000"/>
<rect x="0" y="28" width="20" height="7" fill="#fd8010"/><rect x="21" y="28" width="20" height="7" fill="#ffe000"/><rect x="42" y="28" width="20" height="7" fill="#00e676"/><rect x="84" y="28" width="20" height="7" fill="#fd8010"/><rect x="105" y="28" width="20" height="7" fill="#ffe000"/>
<circle cx="90" cy="60" r="3" fill="#ffe000"/><path d="M90 60L106 75" stroke="#ffffff"/><rect x="64" y="116" width="32" height="4" fill="#ffffff"/>''', "L/R:MOVE A:START"),
    "sokoban": ("SOKOBAN", "#00e676", '''
<rect x="25" y="23" width="18" height="18" fill="#001f8f"/><rect x="43" y="23" width="18" height="18" fill="#00ffff"/><rect x="61" y="23" width="18" height="18" fill="#001f8f"/><rect x="79" y="23" width="18" height="18" fill="#001f8f"/><rect x="97" y="23" width="18" height="18" fill="#001f8f"/>
<rect x="25" y="41" width="18" height="18" fill="#001f8f"/><rect x="43" y="41" width="18" height="18" fill="#ffe000"/><rect x="61" y="41" width="18" height="18" fill="#8b4513"/><rect x="79" y="41" width="18" height="18" fill="#00e676"/><rect x="97" y="41" width="18" height="18" fill="#001f8f"/>
<rect x="25" y="59" width="18" height="18" fill="#001f8f"/><rect x="43" y="59" width="18" height="18" fill="#001f8f"/><rect x="61" y="59" width="18" height="18" fill="#001f8f"/><rect x="79" y="59" width="18" height="18" fill="#001f8f"/><rect x="97" y="59" width="18" height="18" fill="#001f8f"/>
<text x="67" y="53" fill="#ffffff" font-family="monospace" font-size="12">■</text>''', "ARROWS:MOVE A:RESET"),
    "gomoku": ("GOMOKU", "#ffffff", '''
<rect x="25" y="20" width="105" height="92" fill="#00a060"/>
<path d="M32 27h91M32 34h91M32 41h91M32 48h91M32 55h91M32 62h91M32 69h91M32 76h91M32 83h91M32 90h91M32 97h91M32 104h91M32 27v77M39 27v77M46 27v77M53 27v77M60 27v77M67 27v77M74 27v77M81 27v77M88 27v77M95 27v77M102 27v77M109 27v77M116 27v77M123 27v77" stroke="#001a10" stroke-width="1"/>
<circle cx="67" cy="62" r="4" fill="#000000"/><circle cx="81" cy="55" r="4" fill="#ffffff"/><circle cx="95" cy="69" r="4" fill="#000000"/><rect x="76" y="72" width="11" height="11" fill="none" stroke="#f80000"/>''', "ARROWS:MOVE A:PLACE"),
    "maze": ("MAZE", "#ffe000", '''
<path d="M36 23h84v14H51v14h54v14H66v14h54v14H36V65h15V51H36z" fill="#001f8f"/>
<rect x="41" y="28" width="6" height="6" fill="#ffe000"/><rect x="111" y="94" width="6" height="6" fill="#00e676"/>
<text x="7" y="25" fill="#f80000" font-family="monospace" font-size="8">L:3</text>''', "ARROWS:MOVE A:HINT"),
    "racing": ("RACING", "#f80000", '''
<path d="M35 17h90l18 105H17z" fill="#2b2b33" stroke="#ffffff"/>
<path d="M80 18v16M80 47v16M80 76v16M80 105v16" stroke="#ffe000" stroke-width="3" stroke-dasharray="10 8"/>
<rect x="69" y="85" width="22" height="14" rx="3" fill="#00ffff"/><rect x="45" y="51" width="22" height="14" rx="3" fill="#f80000"/><rect x="98" y="31" width="22" height="14" rx="3" fill="#fd8010"/>
<text x="5" y="25" fill="#ffe000" font-family="monospace" font-size="8">T:18s</text>''', "L/R:STEER B:EXIT"),
    "tetris": ("TETRIS", "#00ffff", '''
<rect x="44" y="18" width="70" height="99" fill="#11111d" stroke="#ffffff"/>
<path d="M58 31h7v7h7v7h-7v7h-7v-7h-7v-7h7z" fill="#00ffff"/><path d="M79 55h7v7h7v7h-7v7h-7v-7h-7v-7h7z" fill="#ffe000"/><path d="M93 90h7v7h7v7H93v-7h-7v-7h7z" fill="#f80000"/>
<path d="M51 109h7v7h-7zM58 109h7v7h-7zM65 109h7v7h-7zM72 109h7v7h-7zM79 109h7v7h-7zM86 109h7v7h-7zM93 109h7v7h-7z" fill="#00e676"/>''', "A:ROT D:DROP"),
    "air-battle": ("AIR BATTLE", "#ffe000", '''
<circle cx="18" cy="31" r="1" fill="#ffffff"/><circle cx="45" cy="47" r="1" fill="#ffffff"/><circle cx="126" cy="28" r="1" fill="#ffffff"/><circle cx="146" cy="72" r="1" fill="#ffffff"/>
<path d="M80 91l-4 13h8zM80 98l-12 5h8l4 6 4-6h8z" fill="#00ffff"/><path d="M38 43h12l4 5-4 5H38l-4-5z" fill="#f80000"/><path d="M120 59h12l4 5-4 5h-12l-4-5z" fill="#fd8010"/>
<rect x="80" y="61" width="2" height="18" fill="#ffe000"/><rect x="80" y="52" width="2" height="5" fill="#ff00ff"/>
<text x="4" y="25" fill="#ffe000" font-family="monospace" font-size="8">S:12 L:7</text>''', "L/R MOVE  UP:FIRE"),
    "2048": ("2048", "#ffe000", '''
<rect x="27" y="22" width="106" height="92" rx="3" fill="#402000"/>
<g font-family="monospace" font-size="10" text-anchor="middle"><rect x="32" y="27" width="22" height="19" fill="#528a"/><text x="43" y="40" fill="#ffffff">2</text><rect x="59" y="27" width="22" height="19" fill="#fd20"/><text x="70" y="40" fill="#000000">8</text><rect x="86" y="27" width="40" height="19" fill="#ffe000"/><text x="106" y="40" fill="#000000">16</text><rect x="32" y="51" width="40" height="19" fill="#f80000"/><text x="52" y="64" fill="#ffffff">32</text><rect x="77" y="51" width="49" height="19" fill="#001f"/><text x="101" y="64" fill="#ffffff">128</text><rect x="32" y="75" width="67" height="19" fill="#07e0"/><text x="65" y="88" fill="#000000">256</text></g>''', "ARROWS:MOVE B:EXIT"),
    "pinball": ("PINBALL", "#fd8010", '''
<rect x="24" y="20" width="112" height="96" rx="14" fill="#08143a" stroke="#00ffff"/>
<circle cx="57" cy="43" r="9" fill="#f80000" stroke="#ffe000"/><circle cx="104" cy="53" r="9" fill="#00e676" stroke="#ffe000"/><circle cx="81" cy="72" r="7" fill="#fd8010" stroke="#ffe000"/>
<circle cx="77" cy="35" r="3" fill="#ffffff"/><path d="M36 100l31-12M124 100L93 88" stroke="#ffe000" stroke-width="6"/><circle cx="83" cy="84" r="4" fill="#ffffff"/>''', "A:LAUNCH L/R:FLIP"),
    "star-run": ("STAR RUN", "#ffe000", '''
<rect x="0" y="18" width="160" height="96" fill="#061b35"/><path d="M0 91h160M0 108h160" stroke="#00a060" stroke-width="3"/>
<path d="M25 49l3 7 8 1-6 5 2 8-7-4-7 4 2-8-6-5 8-1zM119 35l3 7 8 1-6 5 2 8-7-4-7 4 2-8-6-5 8-1z" fill="#ffe000"/>
<path d="M77 80l-5 20h10zM77 88l-12 5h8l4 7 4-7h8z" fill="#00ffff"/><circle cx="49" cy="96" r="4" fill="#f80000"/>''', "L/R:MOVE A:JUMP"),
    "jump-quest": ("JUMP QUEST", "#00e676", '''
<rect x="0" y="18" width="160" height="96" fill="#16114c"/><path d="M0 101h45M61 85h36M111 68h49" stroke="#00e676" stroke-width="6"/>
<path d="M29 87l-4 13h8zM29 94l-9 5h7l2 6 3-6h7z" fill="#ffe000"/><path d="M129 51h7l3 7-7 7h-7l-3-7z" fill="#f80000"/><path d="M145 45v18M139 51h12" stroke="#ffe000" stroke-width="2"/>''', "L/R:MOVE A:JUMP"),
    "pixel-duel": ("PIXEL DUEL", "#f80000", '''
<rect x="5" y="22" width="52" height="5" fill="#00e676"/><rect x="103" y="22" width="52" height="5" fill="#f80000"/>
<path d="M26 55h17v22H26zM30 48h9v8h-9zM21 59h5v13h-5zM43 59h5v13h-5z" fill="#00ffff"/><path d="M114 55h27v17h-27zM119 48h17v8h-17z" fill="#f80000"/><circle cx="122" cy="61" r="2" fill="#000000"/><circle cx="133" cy="61" r="2" fill="#000000"/>
<rect x="5" y="91" width="46" height="16" fill="#001f8f"/><rect x="57" y="91" width="46" height="16" fill="#001f8f"/><rect x="109" y="91" width="46" height="16" fill="#001f8f"/><text x="15" y="102" fill="#ffffff" font-family="monospace" font-size="7">ATTACK</text><text x="68" y="102" fill="#ffffff" font-family="monospace" font-size="7">MAGIC</text><text x="120" y="102" fill="#ffffff" font-family="monospace" font-size="7">HEAL</text>''', "L/R:SEL A:GO B:EXIT"),
    "text-quest": ("TEXT QUEST", "#ffe000", '''
<rect x="5" y="24" width="150" height="43" fill="#2104" stroke="#001f8f"/><text x="10" y="37" fill="#ffffff" font-family="monospace" font-size="7">A quiet path opens ahead...</text><text x="10" y="50" fill="#ffffff" font-family="monospace" font-size="7">The star is somewhere beyond.</text>
<rect x="6" y="78" width="148" height="10" fill="#2945"/><text x="12" y="86" fill="#ffe000" font-family="monospace" font-size="7">&gt; FOLLOW THE LIGHT</text><text x="12" y="100" fill="#ffffff" font-family="monospace" font-size="7">  REST AT THE SHRINE</text>''', "U/D:SEL A:GO B:EXIT"),
    "sudoku": ("SUDOKU", "#ffe000", '''
<rect x="26" y="17" width="108" height="108" fill="#2104" stroke="#ffffff"/>
<g font-family="monospace" font-size="9" text-anchor="middle" fill="#ffffff"><text x="32" y="28">5</text><text x="44" y="28">3</text><text x="68" y="28">7</text><text x="92" y="28">6</text><text x="116" y="28">9</text><text x="128" y="28">8</text><text x="32" y="40">6</text><text x="56" y="40">1</text><text x="80" y="40">9</text><text x="104" y="40">5</text><text x="128" y="40">4</text><text x="44" y="52">9</text><text x="68" y="52">8</text><text x="92" y="52">4</text><text x="116" y="52">6</text><text x="32" y="76">8</text><text x="56" y="76">6</text><text x="80" y="76">3</text><text x="104" y="76">7</text><text x="128" y="76">1</text><text x="44" y="88">4</text><text x="68" y="88">1</text><text x="92" y="88">9</text><text x="116" y="88">5</text></g>
<rect x="26" y="17" width="108" height="108" fill="none" stroke="#ffffff" stroke-width="2"/><rect x="62" y="53" width="12" height="12" fill="#001f8f"/>''', "ARROWS:MOVE A:NUM"),
    "catch-it": ("CATCH IT", "#00e676", '''
<rect x="0" y="18" width="160" height="96" fill="#001b2d"/><circle cx="43" cy="43" r="5" fill="#f80000"/><circle cx="91" cy="63" r="5" fill="#fd8010"/><path d="M121 36c7 5 7 10 0 15-7-5-7-10 0-15z" fill="#ffe000"/><circle cx="66" cy="85" r="5" fill="#f80000"/>
<path d="M65 102h30l-4 12H69z" fill="#ffe000"/><path d="M70 102l-7-7M90 102l7-7" stroke="#ffffff" stroke-width="3"/><text x="8" y="26" fill="#f80000" font-family="monospace" font-size="8">L:2</text>''', "L/R:MOVE B:EXIT"),
    "quiz-time": ("QUIZ TIME", "#ffe000", '''
<rect x="7" y="24" width="146" height="34" fill="#2104"/><text x="14" y="37" fill="#ffffff" font-family="monospace" font-size="7">Which way does the sun rise?</text><text x="14" y="50" fill="#00ffff" font-family="monospace" font-size="7">Choose the correct answer.</text>
<rect x="7" y="66" width="146" height="10" fill="#2945"/><text x="12" y="74" fill="#ffe000" font-family="monospace" font-size="7">&gt; EAST</text><text x="12" y="88" fill="#ffffff" font-family="monospace" font-size="7">  WEST</text><text x="12" y="102" fill="#ffffff" font-family="monospace" font-size="7">  NORTH</text>''', "U/D:SEL A:OK B:EXIT"),
    "dice-duel": ("DICE DUEL", "#ffe000", '''
<rect x="25" y="32" width="42" height="42" fill="#ffffff" stroke="#ffe000"/><rect x="93" y="32" width="42" height="42" fill="#ffffff" stroke="#ffe000"/><circle cx="36" cy="43" r="3" fill="#f80000"/><circle cx="56" cy="63" r="3" fill="#f80000"/><circle cx="104" cy="43" r="3" fill="#f80000"/><circle cx="124" cy="63" r="3" fill="#f80000"/><circle cx="114" cy="53" r="3" fill="#f80000"/><text x="4" y="25" fill="#ffffff" font-family="monospace" font-size="8">P1:$5</text><text x="112" y="25" fill="#ffffff" font-family="monospace" font-size="8">P2:$5</text><text x="52" y="93" fill="#ffe000" font-family="monospace" font-size="8">BIG?</text>''', "L/R:SEL A:OK B:EXIT"),
    "memory": ("MEMORY", "#00e676", '''
<g stroke="#ffffff" stroke-width="1"><rect x="4" y="22" width="35" height="27" fill="#f80000"/><rect x="43" y="22" width="35" height="27" fill="#39e7"/><rect x="82" y="22" width="35" height="27" fill="#ffe000"/><rect x="121" y="22" width="35" height="27" fill="#39e7"/><rect x="4" y="53" width="35" height="27" fill="#39e7"/><rect x="43" y="53" width="35" height="27" fill="#00e676"/><rect x="82" y="53" width="35" height="27" fill="#39e7"/><rect x="121" y="53" width="35" height="27" fill="#f81f"/><rect x="4" y="84" width="35" height="27" fill="#39e7"/><rect x="43" y="84" width="35" height="27" fill="#fd8010"/><rect x="82" y="84" width="35" height="27" fill="#39e7"/><rect x="121" y="84" width="35" height="27" fill="#39e7"/></g><text x="76" y="69" fill="#000000" font-family="monospace" font-size="12">3</text><rect x="81" y="83" width="37" height="29" fill="none" stroke="#ffffff" stroke-width="2"/>''', "ARROWS:MOVE A:FLIP"),
    "mines": ("MINES", "#00e676", '''
<g stroke="#05050a" stroke-width="1"><rect x="4" y="20" width="144" height="90" fill="#4208"/><path d="M22 20v90M40 20v90M58 20v90M76 20v90M94 20v90M112 20v90M130 20v90M4 35h144M4 50h144M4 65h144M4 80h144M4 95h144" stroke="#05050a"/></g><rect x="22" y="20" width="18" height="15" fill="#bdf7"/><text x="28" y="31" fill="#001f" font-family="monospace" font-size="9">1</text><rect x="76" y="50" width="18" height="15" fill="#f80000"/><text x="82" y="61" fill="#ffffff" font-family="monospace" font-size="9">F</text><text x="110" y="31" fill="#f80000" font-family="monospace" font-size="10">*</text><rect x="58" y="65" width="18" height="15" fill="#bdf7"/><text x="64" y="76" fill="#001f" font-family="monospace" font-size="9">2</text>''', "A:OPEN  HOLD FLAG"),
    "pong": ("PONG", "#ffe000", '''
<path d="M0 20h160M0 112h160" stroke="#00ffff" stroke-width="2"/><path d="M80 20v8M80 36v8M80 52v8M80 68v8M80 84v8M80 100v8" stroke="#001f8f" stroke-width="2"/><rect x="8" y="57" width="4" height="20" fill="#ffe000"/><rect x="148" y="43" width="4" height="20" fill="#f80000"/><rect x="92" y="61" width="4" height="4" fill="#ffffff"/><text x="67" y="11" fill="#ffe000" font-family="monospace" font-size="8">2</text><text x="88" y="11" fill="#f80000" font-family="monospace" font-size="8">1</text>''', "UP/DN:MOVE B:EXIT"),
}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for slug, (title, accent, art, hint) in ART.items():
        (OUT / f"game-{slug}.svg").write_text(svg(title, accent, art, hint), encoding="utf-8")
    print(f"generated {len(ART)} previews in {OUT}")


if __name__ == "__main__":
    main()
