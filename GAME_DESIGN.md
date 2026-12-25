# Game design: current direction

Working title: **Battle of Gods**. Abilities are called **casts**. Replaces the old ProjectQuad gun-shooter design.

## One-line pitch
A 5v5 round-based combat game set in a colossal colosseum of the gods: attackers try to awaken a god statue, defenders stop them, and every fight is won by reading your opponent, not by aim alone.

## Setting
- **The Colosseum of the Gods.** A huge circular arena (about the size of a Valorant map) inside a towering, sheer, unclimbable inner wall of dark stone with carved god faces and chains.
- Above the wall: enormous tiers of white marble and gold stands with a crowd so big it feels like millions.
- **The crowd is scenery only.** It has no gameplay role. Its job is grandeur, scale and tension.
- A walkout tunnel opens into the arena at the start of a match.
- Tone: epic, mythic, a little menacing. Golden and marble, dramatic sunset light.
- No deep story. Champions fight in the gods' tournament. That's all a player needs to know.

## Art style
- Stylized cel shading with ink outlines and light hatching, semi-realistic proportions.
- Gold, white marble, warm sunset light. Casts are bright and readable.

## Game mode: attack and defend
- **5v5.** One team attacks, one defends. Teams swap sides at halftime.
- **Two god statues**, one at each site.
- **Attackers win by:** awakening a statue and letting it fully rise, or eliminating the defenders.
- **Defenders win by:** stopping the statue from rising, eliminating the attackers, or running out the clock.
- **Awakening:** only **the Chosen** can awaken a statue, by channelling into it for about 5 s. Once awake, the god slowly rises (about 40 s).
- **Stopping it:** defenders channel into an awakened statue to put it back to sleep.
- There is nothing carried or planted.
- **No buy phase or economy.** Players pick their casts between rounds.

### Rounds and timing
- **Match:** first to **7 round wins**. Sides swap after round 6. At 6–6, round 13 is a sudden-death decider with sides picked by coin flip.
- **Setup phase:** 20 s before each round to pick casts and see who the Chosen is. Barriers keep both teams in spawn.
- **Round timer:** 1:40 for attackers to awaken a statue.
- **After a statue is awakened,** the round clock is replaced by the 40 s rise. Defenders have exactly that long to put it back to sleep.
- Expected match length: about 25–35 minutes. All numbers are starting values to tune in playtesting.

### The Chosen
- Each round, one random attacker is **the Chosen**: the only player who can awaken a statue.
- Revealed during setup, before the round starts, so the team can plan around them.
- **Fair rotation:** nobody is chosen twice in a row, and everyone gets roughly the same number of turns per match.
- If the Chosen goes down, the role passes to the **nearest living teammate**.

### Death
- No respawns during a round.
- Downed players can be revived by a teammate; otherwise they're out until the next round.

## Map
- See **map.png**: a top-down blueprint with gates, alleys, workshops, long streets, two temples, a central plaza with a fallen god statue, terraces, cubbies and tunnels.
- The blueprint was drawn for an older symmetric mode. With attack and defend (sides swap at halftime), the map **does not need to be symmetric**. Next step: adapt it so each statue site has its own approaches, chokepoints and high ground.
- Design rules:
  - Every area has a job and a weakness.
  - Mix tight spaces, mid-range areas and a few exposed perches.
  - No long open sightlines across the map, except one deliberate long street per side.
  - High ground is always visible from somewhere.
  - Several ways into every site.
  - No single high path.

## Combat

### Controls and body
- **No melee.**
- **Right hand carries a short spear.** Every cast is a jab: he draws it back and drives the point at the target, and the cast leaves the tip.
- **Left hand holds the shield.** Hold right click to raise it.

### Basic cast
- A fast, precise golden bolt from the fingertip. It needs real aim.
- **Never staggers.**
- Low damage (roughly 25 hits to kill).
- **Five hits break a raised shield.**
- **Overheat:** firing continuously makes the spear's point glow red and lock for about 1.5 s, so it's fired in bursts.

### Crosshair
- A tiny circle for basic cast.
- It grows to show the area of bigger casts.
- Targeted casts (like Seeker Motes) show a lock marker on the player.

### Shield
- Covers the **front only**. Attacks from the side or behind go around it.
- You can't cast while shielding, and you move slowly.
- **One spell or five basic hits break it.** About 1 s of Flame or all three Seeker Motes count as one spell. **When it breaks:** about 0.5 s of stagger, and it is gone for 5 s, then back at full.

### Dash
- **Two dashes, each back 2 s after it was used.** Two small bars under the crosshair show them.

### Health
- **No automatic healing.** Only heal spells bring health back.

### Reading attacks
- **A wind-up on every cast** (about 0.3 to 0.8 s): the hand charges, and **the cast's symbol appears above the caster's head**. You can't shield during a wind-up.
- **A halo above your head** when something is about to hit you:
  - **Gold:** shield it.
  - **Red:** it can't be blocked, so dodge it.
- After each cast, the hand needs a short beat (about 0.6 s) before the next. No firing four casts in one second.
- **Casts clash:** projectiles that collide cancel out.

### Pacing rules (no one-sided fights, no panic)
- Combos exist, but there's **no combo counter on screen**.
- **Combos are capped at about 3 cast hits, then a knockback** gives the victim breathing room.
- After a freeze or launch, you're **immune to being frozen or launched again for about 3 s**.
- **Any hit breaks a freeze.** A frozen target is one opening, not a free combo.
- Damage drops with each hit in a combo, so landing first is an advantage, not the whole fight.
- Simple combos anyone can learn: freeze, then hit; launch, then hit; pull, then hit.

### Cast interactions
- Fire and Snap clear smoke along their path.
- Fire melts ice: a frozen target hit with Flame thaws instantly but takes extra burn damage.
- Lightning chains further through frozen or grouped enemies.

## Casts: 16 total, 4 per category
> **Being replaced.** New spells and levels are planned in [SPELL_PLAN.md](SPELL_PLAN.md). This section describes what is built today.

Every cast has its own cooldown. Each one has a unique job, so none is just a stronger version of another.

### Short range
| Cast | What it does | Its job |
| --- | --- | --- |
| Flame | A controllable fire stream from the hand for 2 to 3 s. Burns, and leaves burning ground. | Close-range area damage over time |
| Snap | Snap your fingers, and everything around you is blasted back. Low damage. | Making space |
| Quake | Stomp, and the ground ripples outward, launching nearby enemies into the air, where they can't shield. | The launcher |
| Godfist | A giant spectral golden fist blasts out of your hand about 6 m. Huge single-hit damage, heavy on shields. Readable 0.5 s charge. | Burst damage and breaking turtles |

### Mid range
| Cast | What it does | Its job |
| --- | --- | --- |
| Ice Burst | A blast of ice at an area. It freezes anyone caught, and the ground beneath spikes up. | The freeze opener |
| Golden Tether | Lasso a player. Your mouse swings them anywhere; right click yanks them to you on a curve. | Repositioning enemies |
| Chain Arc | Lightning that jumps between enemies standing close together. | Punishing groups |
| Stone Volley | Lift three rocks and fire them together at a mid-range area. | Burst damage on one spot |

### Long range
| Cast | What it does | Its job |
| --- | --- | --- |
| Heaven's Eye | Summon a god-given long weapon of light. Aim down sights, one powerful shot. | Precision sniping |
| Judgment | Open the map, pick a spot, and a pillar of light slams down there about 1 s later. | Planned, map-wide zone denial |
| Seeker Motes | Three homing lights at a locked target. They can be shot down. | Pressure without precise aim |
| Comet | Launch into the sky, hang for a beat to aim, then crash down far away on a target zone. | Long-range engage |

### Utility and defense
| Cast | What it does | Its job |
| --- | --- | --- |
| Smoke | A cloud of sand or smoke you can't see through. | Escapes and blocking sightlines |
| Swap | Trade places with an incoming cast or object. | Last-second escape |
| Sanctuary | A small bubble around you and nearby teammates that blocks the first cast to hit it, then pops. | About a second of guaranteed safety |
| Oracle's Eye | Send a floating eye to an area; enemies inside are revealed to your team for 3 s. | Scouting |

## Ultimates
- **Parked until later.** Every ultimate should do something completely different and be a huge spectacle, so they get designed on their own.
- **First one, built: Divine Arrow (Q).** The sun goes out, he is lifted off the ground, his spear becomes a giant arrow and a winged bow opens in his hand. Aim freely for about 4 seconds, left click to let go.
  - **Flight:** goes through everyone in its way and tears the floor open. 90 damage, shields don't stop it.
  - **Strike:** 0.6 s after it lands, a pillar of light comes down. 85 damage at the centre down to 25 at 12.5 m, then smaller arrows rain for about 2 s (10 each).
  - **Counterplay:** every enemy gets a red warning when it starts. The golden dash goes through the arrow and the blast. Facing the blast with the shield up saves you if you are more than about 6 m from the centre, but the shield breaks. While he draws it he can't be stunned or frozen, takes half damage and can't move.
  - Everyone has this one until more are designed.
- How ultimates charge in a match is still to be decided. In practice it is ready at the start and again 18 s after use.

## Open questions
- [ ] **Final name:** Battle of Gods is the working title. Ideas so far: Ichor, Ordeal.
- [ ] **Camera:** first person (the FPS feel) or third-person over the shoulder (better for reading halos and symbols).
- [x] **Loadout limits:** none per category. Any mix is allowed (decided 24 Dec 2026).
- [ ] **Ultimates:** design the full set and how they charge (Divine Arrow is the first).
- [ ] **Map:** adapt the blueprint for attack and defend, with two statue sites and asymmetric approaches.
- [ ] **Numbers:** health, shield durability, cooldowns, cast damage.
- [ ] **Duel mode** (1v1) as a separate mode.

## Built so far (24 Dec 2026)
- **Lobby:** Play lifts the title away and swings the camera level; no cut, same place and light. The hero stands in the middle. Four open spots are his shield and spear driven into the sand, with a plus over each. Pointing at one wakes it; a friend who joins takes it up and stands there.
- **Online:** Host gives a five-letter code. Friends type the code, or click the lobby under Nearby lobbies. No addresses are shown or typed anywhere. Up to ten, two sides, a free fight, back 3 s after going down; late joiners go straight in. No rounds or winner yet.
- **Codes over the internet** use Epic's free online service and need five ids in `Config/DefaultEngine.ini` under `[BattleOfGods.Online]`. Without them codes work on the same network only.
- **Making the game to send out:** Windows: `Art/scripts/package.sh Shipping`. Mac: `Build Mac App.command`, on a Mac with Unreal 5.8 and Xcode.
- **Spell screen:** five categories, any four spells, click to put one in the lit slot.
- The basic cast and 15 spells work in the arena, with wind-up symbols, damage, hit reactions, shield blocking, screen effects and their own sounds. The first ultimate, Divine Arrow, works on Q.
- **Settings** has a separate slider for the crowd.
- **Practice settings:** cooldowns run at 30% of the listed time. R brings the next four casts, F turns the opponent's attacks on or off.
- **Practice opponent:** one opponent moves, shields, shoots and casts now and then. Two more stand still to be hit.
- **Smoke** blocks sight for about 8 seconds.
