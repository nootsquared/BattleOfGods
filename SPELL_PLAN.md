# Spell plan

Status (24 Dec 2026): **the shield and dash rules, the spell screen and online play are built.** Levels, new spells and the fixes to weak ones are not. Marked **[yours]** = you asked for it. Marked **[idea]** = my suggestion, change or bin it. Every number is a starting value.

They're called **spells** from now on, not casts.

## 1. Picking spells
- **Five categories:** Heals, Shields, Recon, Control, Damage. They replace short, mid, long range and utility. [yours]
- **Any four spells, any mix.** Four heals is allowed. No "one per category" rule. [yours]
- **Clicking a new spell swaps it in.** Your four slots are always shown with one highlighted. Click any spell and it goes into that slot, then the highlight moves to the next one. No deselecting. [yours, slot highlight is my way of doing it]
- The basic cast, your shield, two dashes and an ultimate always come with you, so a full support can still fight.

## 2. Shield and dash rules
| | Now | New |
| --- | --- | --- |
| Basic cast hits to break a shield | 25 | **5** [yours] |
| Spells to break a shield | usually 2 to 7 | **1** [yours] |
| Broken shield is gone for | 2.2 s | **5 s** [yours] |
| Dashes | no limit, about half a second apart | **2, each back after 2 s** [yours] |

- Two small marks sit right under the crosshair, one per dash. A used one refills in place. [yours]
- Spells made of many small hits count as one spell: about 1 s of Flame breaks a shield, or all three Seeker Motes. [idea]
- A shield stops the damage but not the shove. If Snap hits your shield, it breaks and you still go flying. [idea]

## 3 and 4. The spells and levels

Decided 24 Dec 2026: exactly four shields (wall, dome, reinforced shield, Mirror) and four heals (yourself, one teammate, health steal, healing light). No automatic healing. Dropped: Swap, Loaned Shield, Crowd's Favor, Thread of Fate.

## 5. How hard each spell hits today
Judged from the film frames and the game's own numbers.

**Weak, fix first**
| Spell | What's wrong | Fix |
| --- | --- | --- |
| Flame | Reaches only 9 m and reads as a small ball of fire at the end of the spear. Barely moves anyone. | Nearly double the reach, a wide roaring front, people are driven backwards |
| Snap | An open target flies about 14 m, but a shielded one slides under half a metre, and the practice opponent shields a lot. The screen warp is too faint to notice. | Throws people through shields, a big visible ring of bent air, a beat of silence before the crack |
| Chain Arc | One thin flash and it's over. Nothing is left behind. | Thick bolts, bodies lock up as it passes, scorched ground between them |
| Seeker Motes | Pretty in flight, tiny on impact. | They speed up at the end and each hit staggers |
| Stone Volley | Huge when lifted, a small puff when it lands. | The landing has to match the lift: craters, shattering rock |
| Heaven's Eye | Great aiming view, then the shot is a small spark. | A beam across the arena and a target thrown off their feet |

**Not a damage problem, but weak to look at**
| Spell | What's wrong | Fix |
| --- | --- | --- |
| Smoke | Low and small, you can see around it. | Becomes Ash Breath: a stream you sweep |
| Oracle's Eye | Almost invisible once thrown. | Becomes Sky Eye |
| Golden Tether | The swing is fun but ends with nothing. | Let go and they're thrown, with damage if they hit a wall |

**Good, small touches only:** Quake, Ice Burst, Judgment, Comet (its red smoke hides your view for too long after landing), Godfist (great build-up, the hit itself could be bigger), Sanctuary's look.

## 6. Order of work
1. Shield and dash rules, dash marks under the crosshair. **Done.**
2. New spell screen: five categories, click to swap, free mix. **Done.** Online play came next. **Done** for the same network, now with lobby codes.
3. Levels, XP and unlocks.
4. Fix the six weak damage and knockback spells.
5. Practice teammates, then heals. There is nobody friendly to heal in the game yet.
6. New shields and recon.
7. New control and damage spells, a few at a time.

XP can now come from real online matches, but there are no rounds or winners online yet, only a free fight.

## 7. Screens
- **Home screen: keep exactly as it is.** The moving 3D title stays.
- **Settings and controls:** placeholders, leave for now.

# Combat pass, 24 Dec 2026 (what gets built; damage spells wait, except feel and reach)

**Hit scale.** Light (basics 1, 2), medium (basic 3), heavy (any spell), epic (Snap, basic 4, kills, shield break). Only epic hits get a drawn impact frame. Shake is short and falls off with distance; most of the force is carried by bent air, a push of the camera and sound.

**Basic combo.** Four different blows, each cooler: 1 thrust, straight dart. 2 cut from left to right, a crescent that curves in. 3 scoop from below, two darts winding round each other. 4 leap with a full spin (every second time a front flip), spear stabs down, lightning falls out of the sky where he aims: 6.5 instead of 4.5, splash 2.2 m, throws them, breaks the shield. The fourth only comes if at least one of the three before it touched somebody, within 1 s of each other.

## Numbers and purpose
| Spell | Only this one | Numbers | Cost of using it |
|---|---|---|---|
| Mend | most health to one friend | 18 a second, 3 s, 25 m; back in 15 s | friend only, must keep them in view |
| Healing Light | whole team, puts out fire, thaws ice | 9 a second each, you 5, 3.5 s, 15 m; 16 s | slow, no attacks |
| Renew | most health for yourself | 45 over 2.2 s, back-loaded; 18 s | kneeling, any spell stops it |
| Health Steal | healing while fighting | 14 damage, 20 health; 9 s, 5 s if missed | has to hit |
| Rising Wall | shape you draw, blocks people and shots | 8 slabs of 3 bolts or 1 spell each, 10 s; 16 s | falls apart slab by slab |
| Sanctuary | covers the team, moves with you | 4.2 m, up to 6 s, two spells break it; 18 s | you can only walk; people can step in |
| Bronze Skin | walk through fire | shield takes 3 spells for 8 s, no shove; 20 s | back open; ice makes it brittle |
| Mirror | turns their best spell on them | first thing in 2.5 s; 14 s | one bolt wastes it |
| Footprints | where they went and go | 10 s back, 8 s on, 60 m; 14 s | does not show a still man |
| Sky Eye | everyone under it, for the team | you fly it, click to stop it, 30 m, 6 s; 16 s | body stands helpless while flying |
| War Cry | who is ahead, right now | 38 m, wide; shown 4 s, breaks a wind-up; 13 s | they hear you |
| Borrowed Eyes | what one of them sees and does | 4 s, click to stop, then shown 3 s; 14 s | blind to your own surroundings |
| Ice Burst | stop them | 5.6 m, 1.8 s | any hit frees them |
| Quake | off their feet, shield or not | 10 m | roots you |
| Snap | everybody off you | 15 m, thrown 15 to 28 m, shield or not | 8 damage |
| Golden Tether | move one person where you like | 20 m, whip them, let go and they fly | open while holding |
| Ash Breath | sight | stream, clouds 9 s | fire sets it off |
| Hold Fast | one person out | 3 s, untouchable too | you hold still, any hit on you ends it |
| Gravity Flip | a crowd | 12 m wide, up 9 m, slam 10 | slow, dash gets out |
| Held Breath | everything in the air is yours | 16 m, 3 s, your own bolts pile up too | standing still |

## Look, movement, sound, screen (each one only once in the game)
- **Mend** he winds the spear like a spindle, both hands turning tighter; a thread crosses, coils round their chest and is pulled in, a stitch with every pulse. Sound: string drawn tight, rising, a cinch on each pulse, a soft low knot at the end. Screen: a thread of gold closes in from both edges.
- **Healing Light** he tips the spear like a jug and pours; honey-slow light falls, splashes and runs along the floor. Sound: deep warm hum with water in it, voices far back. Screen: light rises from the bottom edge.
- **Renew** plants the spear, drops to a knee, light climbs in a helix up the shaft and his body. Sound: a heartbeat, each one deeper, then one long breath and a bell. Screen: the edge beats with the heart.
- **Health Steal** underhand throw, then rips a fist back to his chest; streams tear out of them and fly home. Sound: wet tearing pulled backwards, a thump when it arrives. Screen: theirs drains of colour, yours beats red gold.
- **Rising Wall** drags the spear up with his whole back, slabs punch out one after another along his view. Sound: the rocks they like, heavier, one hit each. Screen: a short jolt per slab.
- **Sanctuary** spear held overhead, shoulders braced; dome opens. Sound: a huge bronze bowl struck, a held hum. Screen: edges bend like the inside of glass.
- **Bronze Skin** beats spear on shield twice, metal pours over it. Sound: anvil, anvil, pour; every block after is a great bell.
- **Mirror** backhand swing with the shield arm, a gold sheet wipes up. Sound: blade drawn; on return a glass bell backwards and a blast. Screen: the picture flips for a blink.
- **Footprints** sweeps his palm over the sand in a crouch; prints light one after another, running to the newest. Sound: quick soft steps in sand running away from you, each with a low knock. Screen: colours sink, prints stay lit.
- **Sky Eye** throws his head back, arms open; the view leaves his body and flies. Sound: air torn past, then a hush high up. Screen: a round lens, wide view.
- **War Cry** beats the chest, leans in and roars. Sound: a real shout over a low horn, stands answer. Screen: rings ripple outward.
- **Borrowed Eyes** two fingers to the brow. Sound: inhale, heartbeat of the other one. Screen: lids close and open on their view.
- **Ash Breath** hand sweeps, ash pours. Sound: a long low breath through gravel.
- **Hold Fast** throws the open hand out and shuts it. Sound: a vault door, straining metal. Screen (theirs): walls press in.
- **Gravity Flip** turns the spear upside down with a full turn of the arm. Sound: everything drops out, a falling tone that goes up, then the slam. Screen: they roll over with the sky.
- **Held Breath** palm out, still. Sound: the whole arena goes quiet, only a tight ringing; then all of it at once. Screen: colour leaves, only shots keep theirs.
- **Tether** a real whip: whirl, crack, then rope creaking tight. **Snap** a click, silence, then the blast.

## Shield break, death, return
Shield break: it bursts off his arm in pieces, he is knocked back with arms wide for 0.9 s and cannot act, embers drip off the bare arm; the pieces fly back together when it returns, 5 s later. Everybody can see the bare arm.
Death: the blow throws him, he turns to stone in the air (ice, charcoal or light if that killed him), hangs, and bursts. The killer gets one impact frame and a deep hit. Return: a shaft of light, he lands on one knee and the sand jumps.

## Spell against spell
Every spell has one force; every lasting thing reacts to each force. Fire, Frost, Storm, Stone, Air, Light, Ash, Blood, Rope, Cry, Sight, Up (gravity), Still (held breath), Order (shields).
| hits → | Fire on floor | Ash | Ice | Wall | Dome | Mirror | Gravity | Held shots | Cage |
|---|---|---|---|---|---|---|---|---|---|
| Fire | feeds | goes off in a blast | steam | slab glows, burns who touches it | runs round it | back | tower of fire | lights them | bakes, shorter |
| Frost | out, steam | falls as grit | spreads | hot slab bursts, cold one gets stronger | frosts over, holds longer | back, mirror stays | falling ice | shots turn to ice, slower | freezes shut |
| Storm | jumps between fires | whole cloud strikes | runs through everyone on it | earthed | over the skin | back | strikes upward | charges them | opens it |
| Stone | smothers | hole through it | shatters it | chunks fly on | two break it | back | falls upward, rains later | hangs | breaks it |
| Air (Snap) | blown out | blown away | slides them further | slabs thrown outward | rocks it | shatters it | ends it | thrown away from you | rolls it off |
| Light | gold, harmless | clears | thaws | mends it | feeds it | splits | slows the fall | healing shots | soothes, longer |
| Cry | flares | opens | shatters | goes through | rings, seen through | shatters | - louder | drops them | rings, seen |
| Up | tower | lifts away | tears up spikes | slabs torn out, crash down | floats off | tips it | cancels out | all rise | floats |
| Still | flames stand | hangs | - | - | - | - | people hang | adds | - |

# The damage pass (19 spells)
Rule: everything here is a thing you can see, not a coloured ball. Each has one shape, one movement, one sound nobody else has, and one trick on the screen. Big ones (Chariot, Statue's Blade, Dying Star, Comet, Judgment, Stone Hands) get a drawn impact frame; the rest do not.

## Numbers
| Spell | Damage | Reach | Wind-up | Again after | Weak spot |
|---|---|---|---|---|---|
| Flame | 21 a second, drives you back 6 m a second | 16 m | .55 | 10 | short, you stand in the open |
| Stone Volley | 18 each + 8 to everyone within 3 m | far | 1.0 | 12 | slow to lift |
| Chain Arc | 14, then 5 more each jump, locks .8 s | 17 m, jumps 10 m | .40 | 11 | one person alone barely feels it |
| Godfist | 34, throws 25 m | 14 m | .62 | 15 | seen coming |
| Seeker Motes | 3 x 10, each staggers | 45 m | .40 | 12 | can be shot down |
| Heaven's Eye | 55, off their feet | whole arena | .60 | 17 | narrow view |
| Judgment | 45 within 4 m | anywhere | .60 + 1 s | 22 | a second to walk away |
| Comet | 38 within 5.5 m | 65 m | .50 | 24 | you are in the sky for a second |
| Blade Dance | 6 x 8 | 60 m | .50 | 15 | seen the whole time |
| Sunlash | 34 at the tip, 16 along it, 6 close | 11 m | .45 | 10 | too near does nothing |
| Spear Recall | 16 out, 28 back | 70 m | .35 | 11 | no spear until it is home |
| Thunder Step | 26, stuns .4 | 17 m | .35 | 13 | you arrive alone |
| Chariot | 42, throws 20 m | 60 m long, 5 m wide | .75 | 18 | one step sideways |
| Sand Serpent | 38 and up in the air | 5 s of steering | .60 | 18 | you stand still |
| Great Wave | 12, carried; 28 against a wall | 34 m, 15 m wide | .65 | 17 | a dash goes through |
| Sun Brand | 8, then 70% of all your team did in 4 s | 24 m | .45 | 16 | alone it is nothing |
| Stone Hands | 46, stuns .6 | 26 m | .45 + 1 s | 17 | a second to move |
| Dying Star | 20 to 52 as it is fed | pulls from 11 m | .50 | 21 | both hands full |
| Statue's Blade | 60 | the whole arena, 6 m wide | .60 + 2 s | 25 | a huge shadow |

## Look, movement, sound, screen
- **Blade Dance** he draws a half circle over his head with the spear, six swords slide out of the air behind it one by one like a peacock's tail, then drop into a turning ring at the shoulders. Each throw is a flick of the wrist; the sword spins on its length and stays stuck in what it hit. Right click: they all point, a beat, all go. A sword that meets a bolt knocks it away. Sound: six blades drawn, each a step higher; steel singing while they turn. Screen: a thin cut on the hit.
- **Sunlash** the whip uncoils behind him along the floor, burning a line, his whole body turns through and it goes round overhead; the crack is at the tip, thin and white, with a boom behind it. Sound: rope of fire, then a crack like a gun. Screen: heat runs across from one side with the whip.
- **Spear Recall** a javelin throw with run-up body. The spear sticks and hums, a thread of light hangs between it and his empty hand. The pull is hand over hip; it comes back point last, spinning, and slaps into the palm. Sound: javelin, wooden shudder; then air torn backwards and a catch. Screen: the view leans toward the spear on the pull.
- **Thunder Step** he drops low, the body goes white, a jagged line, he slides out of it on the far side already turned round. The floor keeps the scar. The thunder comes late. Screen: negative for two frames, the picture shears.
- **Chariot** strikes the ground with the butt of the spear, the floor cracks behind him, two horses and a chariot of light jump out over his head and go. Sound: hooves, wheels, a scream of horses. Screen: ground bounces with the hooves.
- **Sand Serpent** presses his palm to the floor; the snake stands up out of the paving, the view rides behind its head. It swims through the floor, bites, rears with them in its mouth, and falls apart. Sound: stones dragging, a hiss made of sand, jaws. Screen: sand at the edges.
- **Great Wave** hauls with both arms, back bent, like pulling a net; the wave stands up in claws of foam and goes. Sound: a real wave, close. Screen (theirs): water runs down it.
- **Sun Brand** holds the spear point until it is white, then stamps the air with it; a burning sun sits on their chest and grows a ray for every hit. Then all of it goes off. Sound: iron in water; a match held; a bell with a blast. 
- **Stone Hands** he holds his own hands apart and claps. The big ones do the same. Sound: mountains, then one clap. Screen: squeezes from both sides.
- **Dying Star** cups it, pushes it out with both hands. Dark in the middle, bands of fire, everything loose spirals in. It shrinks to a point, nothing for a blink, then all of it. Sound: a roar pulled inward, silence, blast. Screen: bends towards it.
- **Statue's Blade** points at the stands and draws the arm down. The god there is suddenly 60 m tall, lifts a sword as long as the arena is deep; its shadow lies where it will fall. Sound: bronze groaning, wind, then the biggest hit in the game. Screen: goes dark under the shadow.

## Against everything else
Blades: storm runs from one to the next and adds a shock; fire heats them; still hangs them; a wall keeps them stuck. Lash: lights ash, melts ice, burns a tether. Recall: pulls ash, fire and seekers along behind it; frost on the way back freezes. Step: through ash it charges the cloud; through ice it runs to everyone on it; lands gold through a dome? no, the dome stops it. Chariot: goes through walls, snuffs fire, drags ash behind it; falls into gravity flip. Serpent: cannot cross ice (turns to glass, brittle: breaks early), fire bakes it hard (bites deeper), wave turns it to mud. Wave: puts out fire with steam, freezes solid in frost and stands there as cover, carries lightning to everyone in it, sweeps ash and prints away. Brand: every force adds its own colour to the last blast. Hands: crush walls, cage, ice. Star: eats fire, ash and shots and grows with them; frost makes it small; storm sets it off. Statue: breaks everything in its line.
