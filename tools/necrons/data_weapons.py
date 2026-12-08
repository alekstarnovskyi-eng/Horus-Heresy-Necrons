# Necron weapons transcribed from Codex Xenologica – Necrons v1.5 (Sept 2026).
# Each weapon: name -> list of profiles. A profile is
#   ("R", profile_name, R, FP, RS, AP, D, special_rules, traits)  ranged
#   ("M", profile_name, IM, AM, SM, AP, D, special_rules, traits) melee
# The page number is the source page in the PDF.

def R(name, r, fp, rs, ap, d, sr="-", tr="-"):
    return ("R", name, r, fp, rs, ap, d, sr, tr)


def M(name, im, am, sm, ap, d, sr="-", tr="-"):
    return ("M", name, im, am, sm, ap, d, sr, tr)


WEAPONS = {}
PAGES = {}


def w(name, page, *profiles):
    WEAPONS[name] = list(profiles)
    PAGES[name] = page


# --- Ranged weapon profiles (p.105-109) ---------------------------------
w("Singularity Generator", 105, R("Singularity Generator", 36, 3, 8, 2, 3, "Armourbane, Blast (3), Heavy (S), Shock (Suppressed), Suppressive (1)", "Graviton"))
w("Death Sphere Payload", 105, R("Death Sphere Payload", 18, 1, 10, 2, 2, "Armourbane, Blast (5), Limited (5), Shock (Suppressed), Suppressive (1)", "Bomb, Graviton"))
w("Death Ray", 105, R("Death Ray", 24, 1, 10, 2, 2, "Armourbane, Heavy (D)", "Las"))
w("Heavy Death Ray", 105, R("Heavy Death Ray", 36, 1, 10, 2, 3, "Armourbane, Blast (3), Heavy (D)", "Las"))
w("Exile Beamer", 105, R("Exile Beamer", 12, 1, 6, 2, 3, "Exile", "Assault, Dimensional"))
w("Exile Cannon", 105, R("Exile Cannon", 18, 1, 6, 2, 3, "Blast (3), Exile", "Dimensional"))
w("Exile Projector", 105, R("Exile Projector", 24, 1, 6, 2, 3, "Blast (3), Exile", "Dimensional"))
w("Portal of Exile", 105, R("Portal of Exile", "T", 1, 6, 2, 3, "Exile, Template", "Dimensional"))
w("Doomsday Blaster", 106,
  R("Doomsday Blaster - Low Power", 24, 1, 8, 3, 2, "Blast (3)", "Las"),
  R("Doomsday Blaster - High Power", 48, 0, 10, 2, 3, "Blast (5), Heavy (FP), Ponderous", "Las"))
w("Doomsday Cannon", 106,
  R("Doomsday Cannon - Low Power", 36, 1, 8, 3, 2, "Blast (3)", "Las"),
  R("Doomsday Cannon - High Power", 72, 0, 10, 2, 3, "Blast (5), Heavy (FP), Ponderous", "Las"))
w("Doomsday Annihilator", 106,
  R("Doomsday Annihilator - Low Power", 36, 1, 8, 3, 3, "Blast (7)", "Las"),
  R("Doomsday Annihilator - High Power", 72, 0, 10, 2, 4, "Blast (10), Heavy (FP), Ponderous", "Las"))
w("Enmitic Disintegrator", 106, R("Enmitic Disintegrator", 18, 1, 6, 5, 1, "Breaching (6+), Critical Hit (5+), Pistol", "Assault, Enmitic"))
w("Enmitic Annihilator", 106, R("Enmitic Annihilator", 18, 1, 6, 5, 1, "Blast (3), Breaching (6+), Critical Hit (5+)", "Enmitic"))
w("Enmitic Exterminator", 106, R("Enmitic Exterminator", 36, 1, 6, 4, 1, "Blast (5), Breaching (6+), Critical Hit (5+), Heavy (RS)", "Enmitic"))
# Twin Enmitic Exterminator is offered as an option (Annihilation Barge) but has no profile in the
# codex; the twin variant is modelled on the codex's own twin pattern (double FP).
w("Twin Enmitic Exterminator", 106, R("Twin Enmitic Exterminator", 36, 2, 6, 4, 1, "Blast (5), Breaching (6+), Critical Hit (5+), Heavy (RS)", "Enmitic"))
w("Nanoscarab Scouring Beam", 106, R("Nanoscarab Scouring Beam", 12, 2, 5, 4, 1, "Entropic (5+)", "Assault, Nano"))
w("Atomisation Beam", 106, R("Nanoscarab Atomisation Beam", 12, 3, 6, 4, 1, "Entropic (5+)", "Nano"))
w("Gauss Scalpel", 107, R("Gauss Scalpel", 12, 1, 4, 5, 1, "Entropic (6+)", "Assault, Gauss"))
w("Gauss Flayer", 107, R("Gauss Flayer", 24, 2, 4, 5, 1, "Entropic (6+)", "Gauss"))
w("Twin Gauss Flayer", 107, R("Twin Gauss Flayer", 24, 4, 4, 5, 1, "Entropic (6+)", "Gauss"))
w("Gauss Flayer Array", 107, R("Gauss Flayer Array", 24, 5, 4, 5, 1, "Entropic (6+), Ordnance (FP)", "Gauss"))
w("Gauss Reaper", 107, R("Gauss Reaper", 12, 2, 5, 4, 1, "Entropic (6+)", "Assault, Gauss"))
w("Twin Gauss Reaper", 107, R("Twin Gauss Reaper", 12, 4, 5, 4, 1, "Entropic (6+)", "Assault, Gauss"))
w("Gauss Blaster", 107, R("Gauss Blaster", 24, 2, 5, 4, 1, "Entropic (6+)", "Gauss"))
w("Twin Gauss Blaster", 107, R("Twin Gauss Blaster", 24, 4, 5, 4, 1, "Entropic (6+)", "Gauss"))
w("Gauss Flux Arc", 107, R("Gauss Flux Arc", 24, 6, 5, 4, 1, "Entropic (6+)", "Gauss"))
w("Gauss Slicer", 107, R("Gauss Slicer", 24, 4, 5, 4, 1, "Entropic (6+)", "Gauss"))
w("Gauss Cannon", 107, R("Gauss Cannon", 24, 3, 6, 3, 1, "Entropic (5+)", "Gauss"))
w("Heavy Gauss Cannon", 107, R("Heavy Gauss Cannon", 48, 1, 9, 2, 1, "Entropic (4+), Heavy (D)", "Gauss"))
w("Twin Heavy Gauss Cannon", 107, R("Twin Heavy Gauss Cannon", 48, 2, 9, 2, 1, "Entropic (4+), Heavy (D)", "Gauss"))
w("Gauss Destructor", 107, R("Gauss Destructor", 36, 1, 10, 2, 2, "Entropic (4+), Ordnance (D)", "Gauss"))
w("Twin Gauss Destructor", 107, R("Twin Gauss Destructor", 36, 2, 10, 2, 2, "Entropic (4+), Ordnance (D)", "Gauss"))
w("Gauss Exterminator", 107, R("Gauss Exterminator", 72, 2, 10, 2, 2, "Entropic (4+), Ordnance (D), Skyfire", "Gauss"))
w("Gauss Annihilator", 107,
  R("Gauss Annihilator - Beam Cannon", 120, 3, 12, 1, 6, "Entropic (4+), Skyfire", "Gauss"),
  R("Gauss Annihilator - Flux Arc", 24, 16, 6, 3, 1, "Entropic (6+)", "Gauss"))
w("Tesla Caster", 107, R("Tesla Caster", 12, 1, 5, "-", 1, "Tesla (6+)", "Arc, Assault"))
w("Tesla Carbine", 107, R("Tesla Carbine", 24, 2, 5, "-", 1, "Tesla (6+)", "Arc, Assault"))
w("Twin Tesla Carbine", 107, R("Twin Tesla Carbine", 24, 4, 5, "-", 1, "Tesla (6+)", "Arc, Assault"))
w("Tesla Cannon", 107, R("Tesla Cannon", 30, 4, 6, "-", 1, "Tesla (6+)", "Arc"))
w("Tesla Destructor", 107, R("Tesla Destructor", 36, 4, 7, "-", 1, "Tesla (6+), Ordnance (FP)", "Arc"))
w("Twin Tesla Destructor", 107, R("Twin Tesla Destructor", 36, 4, 7, "-", 1, "Tesla (4+), Ordnance (FP)", "Arc"))
w("Tesla Sphere", 107, R("Tesla Sphere", 24, 5, 7, "-", 1, "Tesla (4+)", "Arc"))
w("Heat Beamer", 108,
  R("Heat Beamer - Dispersed Beam", "T", 1, 4, 5, 1, "Panic (1), Template", "Assault, Flame"),
  R("Heat Beamer - Cutting Beam", 12, 1, 7, 2, 2, "Melta (6)", "Melta"))
w("Heat Ray", 108,
  R("Heat Ray - Dispersed Beam", "T", 1, 5, 4, 1, "Panic (2), Template", "Flame"),
  R("Heat Ray - Focussed Beam", 24, 1, 9, 2, 4, "Heavy (RS), Melta (8)", "Melta"))
w("Heat Cannon", 108,
  R("Heat Cannon - Scouring Ray", "T", 1, 7, 4, 2, "Panic (2), Template", "Flame"),
  R("Heat Cannon - Focussed Bombardment", 36, 1, 10, 2, 4, "Barrage, Blast (3), Melta (12)", "Melta"))
w("Particle Caster", 108, R("Particle Caster", 12, 2, 6, 5, 1, "Breaching (6+), Pistol", "Assault, Particle"))
w("Particle Beamer", 108, R("Particle Beamer", 24, 1, 6, 4, 1, "Blast (3), Breaching (6+)", "Particle"))
w("Twin Particle Beamer", 108, R("Twin Particle Beamer", 24, 1, 6, 4, 2, "Blast (3), Breaching (5+)", "Particle"))
w("Projected Particle Shredder", 108, R("Projected Particle Shredder", 24, 1, 7, 4, 2, "Blast (5), Breaching (6+), Heavy (AP)", "Particle"))
w("Particle Whip", 108, R("Particle Whip", 36, 1, 9, 3, 2, "Armourbane, Blast (5), Breaching (5+), Ordnance (D)", "Particle"))
w("Synaptic Disintegrator", 108, R("Synaptic Disintegrator", 48, 1, 5, 4, 1, "Heavy (FP), Poisoned (2+), Pinning (0), Precision (4+)", "Neuro"))
w("Synaptic Obliterator", 108, R("Synaptic Obliterator", 72, 2, 10, 2, 2, "Ordnance (FP), Poisoned (2+), Pinning (3), Precision (4+)", "Neuro"))
w("Tesseract Drive", 109,
  R("Tesseract Drive - Solar Fire", 48, 2, 7, 2, 2, "Blast (3), Ordnance (D), Overload (2), Suppressive (2)", "Flame"),
  R("Tesseract Drive - Particle Hurricane", "T", 1, 8, 3, 2, "Breaching (6+), Pinning (2), Overload (3), Template", "Particle"),
  R("Tesseract Drive - Seismic Lash", 24, 5, 5, 4, 2, "Ordnance (FP), Overload (1), Suppressive (3)", "Quake"))
w("Gauntlet of Fire", 109, R("Gauntlet of Fire", "T", 1, 4, 5, 1, "Panic (1), Template", "Assault, Flame"))
w("Tachyon Arbalest", 109, R("Tachyon Arbalest", 120, 1, 10, 2, 4, "Critical Hit (3+), Heavy (D), Limited (1), Precision (4+)", "Arkana"))

# --- Melee weapon profiles (p.110) -------------------------------------
w("Voidblade", 110, M("Voidblade", "I", "A", "S", 4, 1, "Critical Hit (6+), Entropic (4+)", "Power"))
w("Hyperphase Sword", 110, M("Hyperphase Sword", "I", "A", "S", 3, 1, "Breaching (6+)", "Power"))
w("Hyperphase Thresher", 110, M("Hyperphase Thresher", "I", "A", "+1", 3, 1, "Breaching (6+)", "Power"))
w("Pair of Hyperphase Threshers", 110, M("Pair of Hyperphase Threshers", "I", "+2", "+1", 3, 1, "Breaching (6+)", "Power"))
w("Hyperphase Reapblade", 110, M("Hyperphase Reapblade", "-1", "A", "+2", 3, 1, "Breaching (5+), Reaping Blow (2)", "Power"))
w("Pair of Hyperphase Reapblades", 110, M("Pair of Hyperphase Reapblades", "-1", "A", "+2", 3, 2, "Breaching (5+), Reaping Blow (2)", "Power"))
w("Staff of Light", 109,
  M("Staff of Light (Melee)", "+2", "A", "S", 3, 1, "-", "Power"),
  R("Staff of Light (Ranged)", 12, 3, 5, 3, 1, "-", "Assault, Las"))
w("Rod of Covenant", 109,
  M("Rod of Covenant (Melee)", "I", "A", "S", 2, 1, "-", "Power"),
  R("Rod of Covenant (Ranged)", 12, 1, 5, 2, 1, "-", "Assault, Las"))
w("Warscythe", 110, M("Warscythe", "I", "A", "+2", 2, 2, "Armourbane, Reaping Blow (1)", "Power"))
w("Voidscythe", 110, M("Voidscythe", "-2", "A", "+4", 2, 2, "Critical Hit (6+), Entropic (2+)", "Power"))
w("Cryptotendrils", 110, M("Cryptotendrils", "+4", 3, 3, "-", 1, "Rending (6+), Breaching (4+)", "-"))
w("Disruption Bayonet", 110, M("Disruption Bayonet", "I", "A", "S", "-", 1, "Entropic (6+)", "Entropic"))
w("Deconstructor Mandibles", 110, M("Deconstructor Mandibles", "I", "A", "S", "-", 1, "Entropic (5+)", "Entropic"))
w("Flensing Claw", 110, M("Flensing Claw", "I", "A", "S", 5, 1, "Shred (6+)", "Flensing"))
w("Pair of Flensing Claws", 110, M("Pair of Flensing Claws", "I", "+2", "S", 5, 1, "Shred (6+)", "Flensing"))
w("Wraith Scythes", 110, M("Wraith Scythes", "I", "A", "S", 5, 1, "Rending (6+), Breaching (5+)", "Flensing"))
w("Phase-Tunnel Cutters", 110, M("Phase-Tunnel Cutters", "I", "A", "S", "-", 1, "Entropic (4+)", "Entropic"))
w("Photonic Assault Claw", 110, M("Photonic Assault Claw", "+3", "A", "S", 4, 1, "Breaching (4+), Shred (6+)", "Flensing"))
w("Constructor Claw", 110, M("Constructor Claw", "I", "A", "S", 4, 2, "-", "-"))
w("Pair of Constructor Claws", 110, M("Pair of Constructor Claws", "I", "+2", "S", 4, 2, "-", "-"))
w("Stalker Heavy Claws", 110, M("Stalker Heavy Claws", "I", "A", "S", 4, 3, "-", "-"))
w("Seraptek Heavy Scythes", 110,
  M("Seraptek Heavy Scythes - Impaling Strike", "-1", "A", "+4", 2, 6, "Armourbane", "-"),
  M("Seraptek Heavy Scythes - Reaping Strike", "I", "A", "+2", 2, 3, "Reaping Blow (3)", "-"))

# --- Crypto-Arkana weapons (p.20-25) ------------------------------------
w("Aeonstave", 20,
  M("Aeonstave (Melee)", "+5", "A", "S", 3, 1, "Aeon Breach (5+)", "Arkana, Power"),
  R("Aeonstave (Ranged)", 18, 2, 5, 2, 1, "Aeon Breach (5+)", "Arkana"))
w("Entropic Lance", 20,
  M("Entropic Lance (Melee)", "I", "A", "+4", 3, 2, "Armourbane, Entropic (4+)", "Arkana, Power"),
  R("Entropic Lance (Ranged)", 18, 1, 8, 2, 2, "Armourbane, Entropic (4+)", "Arkana"))
w("Tempest Lance", 21,
  M("Tempest Lance (Melee)", "I", "A", "S", 3, 1, "Tesla (4+)", "Arkana, Arc"),
  R("Tempest Lance (Ranged)", 18, 2, 7, "-", 1, "Tesla (4+)", "Arkana, Arc"))
w("Voltaic Staff", 21,
  M("Voltaic Staff (Melee)", "+1", "+2", "S", 4, 1, "Shock (Suppressed)", "Arkana, Arc"),
  R("Voltaic Staff (Ranged)", 18, 4, 4, 4, 1, "Shock (Suppressed), Suppressive (1)", "Arkana, Arc"))
w("Lightning Field", 21, R("Lightning Field", 10, 6, 7, "-", 1, "Retaliate, Suppressive (0)", "Arc"))
w("Harp of Dissonance", 22,
  M("Harp of Dissonance (Melee)", "I", "A", "+2", 3, "D3", "Entropic (3+)", "Arkana, Power"),
  R("Harp of Dissonance (Ranged)", "∞", 1, 6, "-", "D3", "Entropic (3+), Precision (3+)", "Arkana"))
w("Tremorglaive", 22,
  M("Tremorglaive (Melee)", "-1", "A", "+3", 3, 2, "-", "Arkana, Power"),
  R("Tremorglaive (Ranged)", 36, 6, 4, "-", 1, "Pinning (1), Shock (Pinning)", "Arkana"))
w("Gaze of Flame", 23, R("Gaze of Flame", 8, 6, 4, 5, 1, "Panic (0)", "Assault, Flame"))
w("Solar Pulse", 23, R("Solar Pulse", 48, 1, 3, "-", 1, "Blast (5), Shock (Suppressed), Suppressive (2)", "Arkana"))
w("Quantum Orb", 23, R("Quantum Orb", "T", 1, 6, 2, 2, "Exile, Limited (1), Template", "Assault, Arkana, Dimensional"))
w("Eldritch Lance", 23,
  M("Eldritch Lance (Melee)", "+1", "A", "+1", 2, 1, "Armourbane", "Arkana, Power"),
  R("Eldritch Lance (Ranged)", 36, 1, 8, 2, "D3", "Armourbane", "Arkana"))
w("Plasmic Lance", 23,
  M("Plasmic Lance (Melee)", "I", "A", "+1", 4, 1, "Breaching (4+)", "Arkana, Power"),
  R("Plasmic Lance (Ranged)", 18, 3, 6, 4, 1, "Breaching (4+)", "Arkana"))
w("Abyssal Staff", 24,
  M("Abyssal Staff (Melee)", "I", "A", "+4", 3, 1, "Scourge (Cool)", "Arkana"),
  R("Abyssal Staff (Ranged)", "T", 1, 8, 2, 1, "Scourge (Cool), Pinning (1)", "Arkana"))
w("Doom Lance", 24,
  M("Doom Lance (Melee)", "I", "A", "+6", 2, "D3", "Scourge (Cool)", "Arkana"),
  R("Doom Lance (Ranged)", 24, 1, 10, 2, "D3", "Scourge (Cool), Precision (4+)", "Arkana"))
w("Solar Staff", 25,
  M("Solar Staff (Melee)", "I", "A", "+1", 3, 1, "-", "Arkana"),
  R("Solar Staff (Ranged)", 48, 3, 6, 3, 1, "Suppressive (1)", "Arkana"))
w("Meteor Staff", 25,
  M("Meteor Staff (Melee)", "-1", "A", "+2", 3, 2, "Shock (Stunned)", "Arkana, Power"),
  R("Meteor Staff (Ranged)", 24, 1, 8, 5, 1, "Barrage, Blast (3), Stun (1)", "Arkana"))

# --- Lords of War / C'Tan / Dramatis Personae weapons -------------------
w("Unmaking Touch", 78, M("Unmake", "I", "A", "S", 2, 3, "-", "-"))
w("Scythe of Aza'gorod", 79,
  M("Scythe of Aza'gorod - Entropic Strike", "-2", "-1", "S", 2, 6, "Aeon Breach (5+)", "Entropic"),
  M("Scythe of Aza'gorod - Reaping Strike", "I", "A", "S", 2, 2, "Reaping Blow (2)", "Entropic"))
w("Fists of Mephet'ran", 80, M("Fists of Mephet'ran", "I", "A", "S", 2, 3, "-", "-"))
w("Spear of Mag'ladroth", 81,
  M("Spear of Mag'ladroth (Melee)", "I", "A", "S", 2, 3, "Armour-breaker (3+)", "Arkana"),
  R("Spear of Mag'ladroth (Ranged)", 12, 3, 9, 2, 2, "Armourbane, Armour-breaker (4+)", "-"))
w("Breath of Nyadra'zatha", 82, M("Breath of Nyadra'zatha", "I", "A", "S", 2, 2, "Aflame (2), Deflagrate (6)", "-"))
w("Swarm of Iash'uddra", 83, M("Swarm of Iash'uddra", "I", "+2", "+2", 2, 2, "Entropic (3+)", "Flensing"))
w("Empathic Obliterator", 114, M("Empathic Obliterator", "-1", "A", "+2", 3, 1, "Breaching (6+), Psionic Shockwave", "Power"))
w("Tesseract Labyrinths", 114, M("Tesseract Labyrinths", "+3", 1, 6, 2, 3, "Exile, Limited (3), Precision (4+)", "Dimensional"))
w("Staff of Tomorrow", 116, M("Staff of Tomorrow", 12, "A", "S", 2, 1, "Aeon Breach (6+), Critical Hit (6+)", "Arkana"))
w("Empyric Overcharger", 119, R("Empyric Overcharger", 12, 1, 5, "-", 1, "Blast (3), Psy-Shock", "Arkana, Assault"))
w("The Obsidax", 122, M("The Obsidax", "I", "A", "S", 3, 3, "Breaching (5+)", "Power"))
w("Staff of the Destroyer", 125,
  M("Staff of the Destroyer (Melee)", "I", "A", "+1", 2, 1, "Critical Hit (6+)", "Power"),
  R("Staff of the Destroyer (Ranged)", 18, 3, 6, 2, 1, "-", "Assault, Las"))
w("Scythe of Oblation", 127, M("Scythe of Oblation", "I", "A", "+2", 2, 2, "Armourbane, Critical Hit (6+), Reaping Blow (2)", "Power"))
w("Sceptre of Eternal Glory", 130,
  M("Sceptre of Eternal Glory (Melee)", "I", "A", 9, 2, 2, "Armour-Breaker (3+), Armourbane, Reaping Blow (1)", "Power"),
  R("Sceptre of Eternal Glory (Ranged)", 24, 1, 8, 4, 1, "Blast (3), Breaching (6+), Suppressive (1)", "Las"))
w("Staff of Stars", 130,
  M("Staff of Stars (Melee)", "I", 3, 6, 3, 1, "-", "Power"),
  R("Staff of Stars (Ranged)", 24, 6, 6, 3, 1, "-", "Las"))
w("Scythe of Dust", 130, M("Scythe of Dust", "I", 4, 8, 3, 1, "Breaching (5+)", "Power"))
w("Annihilator Beam", 130, R("Annihilator Beam", 36, 1, 12, 2, 6, "-", "Las"))

# --- Unique powers usable once per battle (shown as weapon profiles) ----
w("Gaze of Death", 79, R("Gaze of Death", "H", 1, 10, 2, 1, "Scourge (Cool), Panic (2), Shock (Suppressed)", "Despair"))
w("Cosmic Insanity", 80, R("Cosmic Insanity", 120, 1, 3, 2, 1, "Barrage, Blast (10), Stun (3)", "Despair"))
w("Voltaic Storm", 81, R("Voltaic Storm", 18, 5, 8, 2, 2, "Armour-Breaker (3+), Shock (Suppressed), Suppressive (2)", "Arc"))
w("Soul Blaze", 82, R("Soul Blaze", 12, "2D6", 8, 4, 2, "Pinning (1)", "Arc"))
w("The Storm Cometh", 126, R("The Storm Cometh", 48, 1, 8, "-", 1, "Blast (5), Suppressive (1)", "Arc"))

# --- Powers of the C'Tan (p.100) ----------------------------------------
CTAN_POWERS = [
    R("1: Aetheric Thunder", 36, 2, 9, 2, 2, "Armourbane, Tesla (4+)", "Arc"),
    R("2: Antimatter Meteor", 36, 1, 8, 4, 3, "Barrage, Blast (7), Breaching (6+)", "-"),
    R("3: Cosmic Fire", "H", 1, 7, 4, 2, "Hellstorm, Panic (2)", "Flame"),
    R("4: Seismic Assault", 36, 15, 6, 4, 2, "Pinning (2), Shock (Pinned)", "-"),
    R("5: Sky of Falling Stars", 36, 4, 7, 4, 3, "Barrage, Blast (3), Pinning (2)", "Flame"),
    R("6: Time's Arrow", 36, 1, 10, 2, 10, "Aeon Breach (4+), Precision (2+)", "Entropic"),
]
