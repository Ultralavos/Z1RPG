import json, html
pics=json.load(open('pics.json')); M=json.load(open('mon.json'))
def img(p): return f'<img class="sp" src="{pics[p]}" alt="">'
def rng(t): return f'{t[0]}-{t[1]}' if t[0]!=t[1] else f'{t[0]}'
def table(head, rows, cls=''):
    h=''.join(f'<th>{x}</th>' for x in head)
    b=''.join('<tr>'+''.join(f'<td>{c}</td>' for c in r)+'</tr>' for r in rows)
    return f'<div class="tw"><table class="{cls}"><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></div>'

items=[
 ('Weapons',[
  ('stick','Stick','You start with it. 4 + STR ÷ 2.'),
  ('sword0','Blue Stick','The first sword you find. 8 + ¾ STR.'),
  ('sword1','Wood Sword','The second. 12 + STR.'),
  ('sword2','White Sword','The third. 16 + 1¼ STR, and it fires beams.'),
  ('sword3','Magical Sword','The fourth. 20 + 1¼ STR + ½ INT.'),
  ('sword4','Blood Sword','The fifth. 25 + 1½ STR + INT. A critical hit costs 10 MP and heals you for a tenth of it.'),
  ('bow','Bow','Shoots arrows; each arrow costs a rupee.'),
  ('arrow1','Arrows','Wooden first (16 + STR ÷ 2), then silver (40 + INT). Silver arrows finish Ganon.'),
  ('boom1','Boomerangs','Stun enemies and grab items. The magical one costs 2 MP a throw and hurts a little.'),
  ('bomb','Bombs','25 + INT ÷ 4. Open bomb walls and hidden caves.'),
  ('redbomb','Red Bomb upgrade','More bombs, and they turn red: 50 + INT ÷ 2.'),
 ]),
 ('Magic',[
  ('icerod','Ice Rod','5 MP a shot. Strong against Zora, Leevers, Wizzrobes, Like Likes, Zols and Digdoggers.'),
  ('firerod','Fire Rod','5 MP a shot. Strong against Stalfos, Gibdos, Ghinis, Peahats, Pols Voice and Manhandla.'),
  ('book1','Book of Magic','INT +10, max MP +15. Rod shots hit twice as hard; the Fire Rod leaves a flame and the Ice Rod freezes enemies and water.'),
  ('candle1','Candles','Blue: 5 MP, once a screen. Red: 3 MP, any time. Burn bushes. Careful, your own flame can burn you.'),
 ]),
 ('Quest items (choose one, press B)',[
  ('broom','Broom','35 MP: freeze the room\'s enemies (not bosses).'),
  ('necklace','Necklace','45 MP: double DEF for the room.'),
  ('pineapple','Pineapple','35 MP: heal 50 HP.'),
  ('hibiscus','Hibiscus','50 MP: halve every enemy\'s health in the room.'),
  ('lens','Magnifying Lens','10 MP: see bomb walls (grey) and walk-through walls (orange).'),
 ]),
 ('Tools',[
  ('raft','Raft','Sail from docks.'),('ladder','Ladder','Cross one square of water.'),
  ('recorder','Recorder','Warp to levels you have beaten.'),('bracelet','Power Bracelet','STR +5; push heavy rocks.'),
  ('magickey','Magical Key','Opens every locked door.'),('bait','Bait','Lures enemies; someone hungry wants it.'),
  ('letter','Letter','Opens the potion shop, and gives luck while you hold it.'),
 ]),
 ('Defense and healing',[
  ('ring1','Rings','Blue: DEF × 2. Red: DEF × 2.5. Link\'s tunic changes color.'),
  ('shield','Magic Shield','DEF +5 and blocks more shots.'),
  ('heart','Heart Container','Max HP +15.'),
  ('potion1','Potions','Refill HP and MP. Blue: one use. Red: two.'),
  ('fairy','Fairy','50 HP and 50 MP. A fairy fountain fills both.'),
  ('minipot','Mini potion','10 MP.'),
 ]),
]

mon=table(['Enemy','Health','Damage','XP'],[(n,rng(h),rng(d),rng(x)) for n,h,d,x in M['mon']],'stack')
boss=table(['Boss','Health','Damage','XP'],[(n,h,rng(d),rng(x)) for n,h,d,x in M['boss']],'stack')
shots=table(['Shot','Damage'],[('Octorok rock, boulder','2-4'),('Zora fireball, red Goriya boomerang, red Moblin arrow, old men\'s flames','7-13'),('Blue Moblin arrow','8-15'),('Blue Goriya boomerang','10-16'),('Blade trap','15-25'),('Red Lynel sword','15-25'),('Stalfos sword (2Q dungeons)','12-20'),('Blue Lynel sword, blue Wizzrobe spell','25-35'),('Red Wizzrobe spell','30-50'),('Boss fireballs','15-40'),('Ganon\'s fireball (no multiplier)','50-100')],'stack')

itemhtml=''.join(f'<h3>{g}</h3><div class="items">'+''.join(f'<div class="it">{img(p)}<div><b>{n}</b><p>{t}</p></div></div>' for p,n,t in lst)+'</div>' for g,lst in items)

dun=table(['Level','Floor item','Stair items','Also'],[
 ('1','1','1','heart container, map, compass, triforce'),('2','1','1','"'),('3','—','1','"'),('4','—','1','"'),
 ('5','1','1','"'),('6','1','1','"'),('7','1','1','"'),('8','—','2','"'),('9','—','2','map, compass')],'')

flags=table(['Option','What it does'],[
 ('Overworld quest','1Q, 2Q, 1Q mixed, 2Q mixed or random: which quest\'s overworld. Mixed deals that quest\'s secret caves over both quests\' secret places.'),
 ('Start screen','Vanilla, easy, full or wood sword screen: where Link starts. Easy picks one of 51 screens, full one of 90 anywhere on the map, wood sword screen the wood sword cave\'s screen. The start screen never has monsters.'),
 ('Shuffle overworld','None, all caves, dungeons only, 1-8 open or random. All caves swaps caves, shops and dungeon entrances (caves are dealt by kind in turn - a level, a shop, a secret, a door repair, a money game, a special cave - each onto a random entrance; with a mixed overworld quest, onto the screens with a way in on both quests\' maps plus as many one-quest-only secret places as it takes; with RPG off the wood sword cave is always on a screen that needs no item). Dungeons only swaps the nine dungeon entrances (with a mixed overworld quest: that quest\'s Level 1-6 doors always, three more of both quests\' door spots at random). 1-8 open is all caves with levels 1-8 on entrances that need no item to reach or go in.'),
 ('Shuffle Armos','The Armos that hides an item moves to another Armos screen.'),
 ('Shuffle any roads','The four Any Road caves shuffle too (with the overworld shuffle).'),
 ('Shuffle major items','Major items swap places across dungeons, caves, trades and shops.'),
 ('Maps and compasses','Shuffled with the major items, or kept inside their own level.'),
 ('Heart containers','Shuffled with the major items, or kept inside their own level.'),
 ('Dungeon logic','Same as dungeons, 1Q, 2Q, random, 1Q chaos, 2Q chaos or total chaos: which quest\'s rooms, item counts, stairways, old men, walls and monsters the dungeons use, whatever their shapes. 2Q logic also swaps the level numbers 2-3, 4-5 and 7-8. Chaos logic gives each dungeon item a 50/50 chance to be on the floor or in an item cellar; cellars are removed or added to fit. Total chaos keeps the dungeon type\'s quest but deals the dungeons\' items to the levels again (up to seven a level), rolls floor or cellar for each, and gives each level three new item squares. With RPG off, same as dungeons is Classic: items only drop on tiles in rooms that vanilla uses. In 1Q a push-block stair room never has a standing item (random shapes and mixed chaos too, where items also drop two times in three).'),
 ('RPG','On (the default), off or random. Off: the original game - its items, caves, hearts, enemies and shops (prices still spread) - with the other options still at work.'),
 ('Shuffle bomb upgrade men','No, yes or random: the bomb upgrade men move to other levels, trading rooms with old men.'),
 ('Shuffle hungry Goriya','No, yes or random: the hungry Goriya moves to another level (Level 9 too), trading rooms with an old man, who becomes a stat old man. In a level without Goriyas it is a hungry something else.'),
 ('Dungeon','1Q dungeons, 2Q dungeons (the second quest\'s levels, with two extra cellars and two extra floor items; their numbers swap 2-3, 4-5 and 7-8 as in the second quest; their rooms can be shuffled within each dungeon or across all of them, with the second quest\'s walk-through walls, one-way walls and one-way stairways), random shapes (a new shape for every level, every seed) or mixed chaos (any mix of 1Q, 2Q and random shapes).'),
 ('Dungeon room shuffle','Shuffle rooms within each dungeon or across all of them.'),
 ('Extra dungeon entrances','A cut-off part of a dungeon gets its own entrance.'),
 ('Item counter','Off, on, with compass or random: a dungeon\'s items found and its total on the HUD - never, always in a dungeon, or once you have its compass.'),
 ('Level numbers','Shown, hidden, hidden until map or random: the dungeon\'s number over the minimap - LEVEL-N, LEVEL-? always, or LEVEL-? until you have that dungeon\'s map.'),
 ('2Q push block rooms','Push block and stair rooms use second quest layouts.'),
 ('Enemy shuffle','Enemy groups shuffle between dungeons and the overworld.'),
 ('Boss shuffle','Levels 1-8 get random bosses.'),
 ('Shuffle Ganon and Zelda','They move to other rooms of Level 9; Ganon can be required or optional.'),
 ('Player options','Reduce flashing, Up + A menu, Select swaps the B item, No low-health beep (it beeps at 5% of max HP or less with RPG on, at a heart or less with RPG off), Link\'s colors, and the level word (4-6 letters in place of LEVEL, or random). These don\'t change the seed.'),
 ('Spoiler log','Also download a list of where everything went.'),
],'')

xp=table(['Level','XP needed'],[(str(l),str(v)) for l,v in [(2,20),(3,40),(4,60),(5,100),(6,150),(7,200),(8,300),(9,400),(10,600)]]+[('11-30','800, then 200 more each level')],'')

body=f'''
<div class="page cover"><div class="frame"><div class="sub">Instruction Booklet</div><div class="tri"></div><h1>Z1RPG</h1><div class="sub">The Legend of Zelda · Role-Playing Edition</div><div class="row">{img('sword4')}{img('triforce')}{img('ring2')}{img('recorder')}{img('horseshoe')}</div><div class="nes">1 PLAYER · RANDOMIZER</div></div></div>
<div class="page toc" data-n="1"><h2>Contents</h2><p>Thank you for choosing Z1RPG. Hyrule has changed: hearts are now HP, monsters give XP, and every seed deals out a different world. Please read this booklet before you play.</p><ol>{''.join(f'<li><a href="#{i}">{t}</a></li>' for i,t in [('make','Making your game'),('play','Playing'),('stats','Stats and levels'),('items','Items'),('caves','Caves'),('dungeons','Dungeons'),('monsters','Monsters'),('luck','Luck and the horseshoe'),('tips','Tips and tricks')])}</ol></div>

<section id="make" class="page" data-n="2"><h2>Making your game</h2>
<p>Z1RPG is made from your own copy of <i>The Legend of Zelda</i> (USA, PRG0 or PRG1). Everything happens in your browser at <b>ultralavos.github.io/Z1RPG</b>; your ROM never leaves your computer.</p>
<ol><li>Choose your ROM.</li><li>Type a seed, or leave it blank for a random one.</li><li>Pick your options on the Overworld, Dungeons, Items, Enemies and Player tabs, paste a flags code, or choose a preset under the flags box (changing any option makes it Custom).</li><li>Press <b>Build</b> and download the game (.nes), the patch (.ips) or the spoiler log.</li></ol>
<p>The page shows a <b>file code</b>: four pictures that also appear above the first file on the game's file select. Players with the same four pictures are playing the same game.</p>
<p>The <b>seed</b> and the <b>flags</b> code together make a game. Share both and a friend gets the exact same game. Every shuffled seed can be finished.</p>
{flags}
<p class="note">A ROM with custom graphics works too, as long as only its pictures and Link's colors were changed.</p>
</section>

<section id="play" class="page" data-n="3"><h2>Playing</h2>
<p>The game has one save file. Save as usual from the Continue / Save / Retry screen, or turn on the <b>Up + A</b> player option to open it anytime.</p>
<p>The right side of the status bar shows <b>HP</b> and <b>MP</b> (now / max), and <b>ST</b> (strength), <b>DF</b> (defense), <b>IN</b> (intelligence), <b>LV</b> (level), <b>XP</b> and <b>NX</b> (the XP still needed for the next level).</p>
<ul>
<li>You start with a stick and stats the seed rolls: <b>HP 1-16, MP 1-16, STR, INT and DEF 1-5 each</b>. When you continue, you start with half your max HP (at least 50, but never more than your max).</li>
<li>You get 1 MP back each time you enter a new room or screen, plus 1 for every 10 INT.</li>
<li>With both rods, press B in the submenu to switch between them.</li>
<li>Choose a quest item in the submenu, then press B to use its power.</li>
</ul><div class="box"><b>Caution!</b> Hyrule gets tougher as you collect triforce pieces. Enemies hit harder, have more health and give more XP. In dungeons this starts at ×1.5 with no pieces and climbs to ×5 with all eight. The overworld stays at ×1 until you have 3 pieces.</div></section>

<section id="stats" class="page" data-n="4"><h2>Link's stats and leveling</h2>
<div class="cols"><div>
<p><b>HP</b> is your life. Damage is the enemy's hit minus your DEF, but at least a tenth of the hit always gets through.</p>
<p><b>MP</b> powers rods, candles, the magical boomerang and quest items.</p>
<p><b>STR</b> makes your sword (and rod stabs) hit harder. <b>INT</b> powers rods, beams, bombs and silver arrows. Every 10 INT also takes 1 MP off every MP cost (never below 1) and gives you 1 more MP back each room. <b>DEF</b> lowers the damage you take, and rings multiply it.</p>
<p>Defeat enemies to earn <b>XP</b>. XP starts from 0 again at each new level. Each level up raises your stats by an amount the seed decides: <b>HP 4-16, MP 2-6, STR 1-4, INT 1-4, DEF 1-4</b>. The top level is 30.</p>
<p>You can also raise stats with the old men you rescue in dungeons, the Power Bracelet, the Book, heart containers and MP Ups.</p>
</div><div>{xp}</div></div></section>

<section id="items" class="page" data-n="5"><h2>Items</h2>
<p>Swords, arrows, rings, boomerangs and candles are <b>progressive</b>: each one you find is the next in line, so you can never pick up a weaker one.</p>
{itemhtml}
<h3>The enchanter woman</h3>
<p>An old woman in a cave upgrades one item each seed, for 75-125 rupees. She tells you what her upgrade does, for example:</p>
<ul><li><b>Bow:</b> arrows are free.</li><li><b>Raft:</b> every level's map.</li><li><b>Recorder:</b> warp to levels you haven't beaten.</li><li><b>Quest item:</b> half its MP (the lens: free). Never one you'll have to trade away to beat the seed.</li><li><b>Red ring:</b> DEF × 3.</li><li><b>Wand or candle:</b> no MP.</li><li><b>Book or bracelet:</b> bigger stat bonuses.</li><li><b>Magical boomerang:</b> it fetches a room's key, bomb or rupee drop.</li></ul>
</section>

<section id="caves" class="page" data-n="6"><h2>Caves</h2>
<div class="caves">
<div><h3>Wood Sword and Letter caves</h3><p>An old man offers one item each. With items shuffled, it could be anything.</p></div>
<div><h3>Triforce caves</h3><p>Two caves that open only when you have enough triforce pieces: one wants 3-5, the other 6-8.</p></div>
<div><h3>Trade people</h3><p>Five people each want one quest item and give a prize for it. They'll tell you what they want and what you'll get. Every trade also gives you a little luck.</p></div>
<div><h3>The enchanter woman</h3><p>Upgrades one item each seed (see Items).</p></div>
<div><h3>Shops</h3><p>Four shops each sell a few regulars plus one or two major items. Prices change a little every seed.<br>A: mini potion, bombs · B: blue potion, small key · C: bombs, heart · D: small key.</p></div>
<div><h3>Potion shop</h3><p>Show the old woman the letter and she'll sell blue and red potions.</p></div>
<div><h3>Take Any</h3><p>Choose one: a heart container, a red potion or an MP Up.</p></div>
<div><h3>Secrets</h3><p>Hidden rupees. Small 1-20, medium 21-49, large 50-150.</p></div>
<div><h3>Door repair</h3><p>Costs you 15-25 rupees.</p></div>
<div><h3>Money making game</h3><p>Bet rupees and try your luck.</p></div>
<div><h3>Hint caves</h3><p>Pay for hints. Each hint is true: where items are or aren't, what trades give, which area a level is in, which item leads to another ("THE RECORDER WILL LEAD TO THE BOW": both on the way to beating the seed, and you can't get the second without the first), and which items you can skip ("THE RAFT IS OPTIONAL TODAY!": Zelda can be rescued without it). With RPG off, the old men in levels 1-8 give hints like these for free. With extra entrances off, the old man at the dead-end tree (B13) gives one more hint for free. A rare 75-rupee hint asks about the luck horseshoe.</p></div>
<div><h3>Any Roads</h3><p>Four stairways that connect to each other.</p></div>
</div></section>

<section id="dungeons" class="page" data-n="7"><h2>Dungeons</h2>
<p>There are nine levels. Levels 1-8 each hold a triforce piece, a heart container, a map and a compass, plus their major items:</p>
{dun}
<ul>
<li><b>Floor items</b> are in rooms. Most appear when you clear the room.</li>
<li><b>Stair items</b> wait in the cellars at the bottom of stairways.</li>
<li>A room whose stairs are under a <b>push block</b> can hold a standing item, but never one that drops when the room is cleared.</li>
<li>With random shapes or mixed chaos, a level can come in more than one piece, joined by stairways.</li>
</ul>
<h3>The old men</h3>
<ul>
<li><b>Old men you rescue:</b> there's one in each of levels 1-5 and 7, and two each in 6 and 8. Each offers three stat boosts. Take one and the others vanish (about HP +12-18, MP +5-7, or STR, INT or DEF +3-5).</li>
<li><b>Muggers</b> (2Q dungeons only, up to three a seed): "A SACRIFICE IS REQUIRED TO PASS!" He offers three stat losses: the stat names, each with its amount below and a minus. Take one to open his shutters. A stat never drops below 1.</li>
<li><b>Bomb men</b> sell more bomb capacity for 75-125 rupees.</li>
<li><b>Level 9's guardian</b> stands just north of the entrance and won't let you pass without all eight triforce pieces. Three more old men in Level 9 tell you which part of the level Ganon and Zelda are in, and where the silver arrows are.</li>
</ul></section>

<section id="monsters" class="page" data-n="8"><h2>Monsters</h2>
<p>Health, damage and XP are rolled within these ranges every seed. They're <b>base</b> numbers: all three go up with your triforce pieces (see Playing), and your DEF lowers the damage you take.</p>
{mon}
<h3>Bosses</h3>{boss}<p class="note">Ganon doesn\'t use the triforce multiplier: his numbers are already set for the end of the game, and his hits always do at least a fifth of their damage, whatever your DEF.</p>
<h3>Shots and traps</h3>{shots}
</section>

<section id="luck" class="page" data-n="9"><h2>Luck and the horseshoe</h2>
<p><b>Luck</b> is a hidden stat. Each point gives your sword and rod stabs about a 1% chance of a critical hit (double damage), and makes enemies drop items more often.</p>
<ul><li>You start with 1-5 luck.</li><li>Some level ups add 1.</li><li>Each quest item you trade adds 1.</li><li>Holding the letter adds 10, until you show it to the old woman.</li><li><b>The luck horseshoe</b> adds 10.</li></ul>
<p>{img('horseshoe')} In seeds with random shapes or mixed chaos, one level has a hidden room that isn't on its map. You get in through a bomb wall or a wall you can walk through, and the horseshoe waits inside.</p>
</section>

<section id="tips" class="page" data-n="10"><h2>Tips and tricks</h2>
<ul>
<li>Early on, the stick is weak. Level up on the overworld before diving into dungeons.</li>
<li>MP comes back as you walk from screen to screen, so use it.</li>
<li>Rods hit harder as your INT and level go up. A late-game rod is a real weapon.</li>
<li>Rescue the old men in dungeons. Their stat boosts are worth more than a level up.</li>
<li>Your first triforce pieces make the world tougher. Get stronger before you get more of them.</li>
<li>Use the magnifying lens when a dungeon seems to dead-end.</li>
<li>Hint caves never lie.</li>
<li><b>Not everything is in this manual.</b> Some seeds hide surprises: an unexpected room, a person who wants something, a path that shouldn't be there. If something seems out of place, take a closer look.</li>
</ul></section>

<p class="foot" style="text-align:center;color:#ddd">Draft for review · numbers as of version 0.160</p>
'''
css='''
:root{color-scheme:light;--paper:#f6f1e3;--ink:#161412;--gold:#d8a531;--gold2:#a8751a;--red:#b3201c;--rule:#161412}
*{box-sizing:border-box;min-width:0}
body{background:#3a3631;color:var(--ink);font:16px/1.55 "Arial",Helvetica,sans-serif;margin:0;padding:24px max(4vw,12px);overflow-x:clip}
.page{background:var(--paper);max-width:900px;margin:0 auto 28px;padding:clamp(20px,4vw,44px);border:3px solid var(--ink);box-shadow:0 8px 0 rgba(0,0,0,.35);position:relative}
.page::after{content:attr(data-n);position:absolute;bottom:10px;left:0;right:0;text-align:center;font:700 13px "Arial Black",Arial,sans-serif}
.cover{background:linear-gradient(160deg,#f0c457,var(--gold) 45%,var(--gold2));text-align:center;padding-block:60px}
.cover .frame{border:4px double var(--ink);padding:40px 16px}
.cover h1{font:900 clamp(44px,9vw,84px)/1 "Arial Black",Impact,sans-serif;letter-spacing:.02em;margin:10px 0;color:var(--ink);text-shadow:3px 3px 0 #f8e2a4}
.cover .sub{font:700 clamp(15px,2.4vw,20px) "Arial Black",Arial,sans-serif;text-transform:uppercase;letter-spacing:.12em}
.cover .tri{width:0;height:0;margin:18px auto;border-left:46px solid transparent;border-right:46px solid transparent;border-bottom:80px solid var(--ink)}
.cover .nes{display:inline-block;margin-top:22px;background:var(--ink);color:var(--gold);font:700 12px "Arial Black",Arial;padding:6px 12px;letter-spacing:.15em}
.cover .row{display:flex;gap:10px;justify-content:center;flex-wrap:wrap;margin-top:24px}
h2{font:900 clamp(22px,3.6vw,30px)/1.1 "Arial Black",Impact,sans-serif;text-transform:uppercase;letter-spacing:.04em;background:var(--ink);color:var(--paper);display:inline-block;padding:6px 16px 6px 12px;margin:0 0 18px;clip-path:polygon(0 0,100% 0,calc(100% - 12px) 100%,0 100%)}
h3{font:900 17px "Arial Black",Arial,sans-serif;text-transform:uppercase;letter-spacing:.03em;border-bottom:3px solid var(--ink);padding-bottom:3px;margin:1.6rem 0 .6rem}
.toc ol{columns:2;column-gap:40px;font:700 17px Arial;padding-left:1.2em}
.toc a{color:var(--ink);text-decoration:none;border-bottom:2px dotted var(--ink)}
@media(max-width:560px){.toc ol{columns:1}}
.tw{overflow-x:auto;margin:.8rem 0}
table{border-collapse:collapse;width:100%;font-size:15px;border:3px solid var(--ink);background:#fffdf6}
th,td{text-align:left;padding:6px 10px;border:1px solid var(--ink);vertical-align:top}
th{background:var(--ink);color:var(--paper);font:700 13px "Arial Black",Arial;text-transform:uppercase;letter-spacing:.05em}
tbody tr:nth-child(even){background:#efe6cf}
.cols{display:grid;grid-template-columns:minmax(0,3fr) minmax(0,2fr);gap:28px}
@media(max-width:700px){.cols{grid-template-columns:1fr}}
.items{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,260px),1fr));gap:14px 22px}
.it{display:flex;gap:12px;align-items:flex-start}
.it b{font:900 15px "Arial Black",Arial;text-transform:uppercase}
.it p{margin:2px 0 0;font-size:14px}
.sp{width:44px;height:44px;image-rendering:pixelated;background:#000;border:2px solid var(--ink);padding:4px;flex:none;vertical-align:middle}
.caves{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,260px),1fr));gap:4px 24px}
.caves h3{margin-top:1rem}
.caves p{font-size:15px;margin:.3rem 0}
.box{border:3px solid var(--ink);padding:12px 16px;background:#fffdf6;margin:1rem 0}
.box b:first-child{font-family:"Arial Black",Arial;text-transform:uppercase}
.note,.foot{font-size:14px}
ol,ul{padding-left:1.3em}li{margin:.25em 0}
@media(max-width:600px){.stack thead{display:none}.stack tr{display:grid;padding:6px 8px;border-bottom:1px solid var(--ink)}.stack td{border:0;padding:2px 0 2px 6.5em;text-indent:-6.5em}.stack td::before{content:attr(data-l);display:inline-block;width:6.5em;text-indent:0;font-weight:700}}
'''
page=f'''<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Z1RPG manual</title>
<style>{css}</style></head><body>{body}
<script>for(const t of document.querySelectorAll('table.stack')){{const h=[...t.rows[0].cells].map(c=>c.textContent);for(const r of [...t.rows].slice(1))[...r.cells].forEach((c,i)=>c.dataset.l=h[i])}}</script></body></html>'''
open('Z1RPG-manual.html','w').write(page); print(len(page))
