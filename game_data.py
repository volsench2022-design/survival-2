"""Data definitions for Ultimate 2D Survival."""

# Tile types
TILE_EMPTY, TILE_GRASS, TILE_DIRT, TILE_STONE, TILE_SAND = 0, 1, 2, 3, 4
TILE_SNOW, TILE_WATER, TILE_LAVA, TILE_WOOD, TILE_COAL = 5, 6, 7, 8, 9
TILE_IRON, TILE_GOLD, TILE_DIAMOND, TILE_CRYSTAL, TILE_MUD = 10, 11, 12, 13, 14
TILE_VINE, TILE_ICE, TILE_CACTUS, TILE_BEDROCK = 15, 16, 17, 18
TILE_FARMLAND, TILE_WHEAT, TILE_TORCH, TILE_CAMPFIRE = 19, 20, 21, 22
TILE_WALL, TILE_PLANKS, TILE_CHEST = 23, 24, 25

TILE_COLORS = {
    TILE_EMPTY: (40, 42, 54), TILE_GRASS: (75, 160, 75), TILE_DIRT: (126, 98, 62),
    TILE_STONE: (110, 110, 120), TILE_SAND: (215, 190, 130), TILE_SNOW: (235, 240, 250),
    TILE_WATER: (60, 110, 200), TILE_LAVA: (255, 140, 50), TILE_WOOD: (120, 80, 45),
    TILE_COAL: (40, 40, 45), TILE_IRON: (172, 146, 120), TILE_GOLD: (225, 190, 85),
    TILE_DIAMOND: (120, 210, 220), TILE_CRYSTAL: (180, 110, 220), TILE_MUD: (100, 72, 40),
    TILE_VINE: (50, 180, 80), TILE_ICE: (160, 210, 235), TILE_CACTUS: (70, 130, 40),
    TILE_BEDROCK: (45, 45, 45), TILE_FARMLAND: (100, 75, 50), TILE_WHEAT: (200, 190, 60),
    TILE_TORCH: (255, 180, 60), TILE_CAMPFIRE: (255, 100, 30), TILE_WALL: (90, 90, 100),
    TILE_PLANKS: (150, 110, 70), TILE_CHEST: (160, 120, 60),
}

SOLID_TILES = {
    TILE_GRASS, TILE_DIRT, TILE_STONE, TILE_SAND, TILE_SNOW, TILE_WOOD, TILE_COAL,
    TILE_IRON, TILE_GOLD, TILE_DIAMOND, TILE_CRYSTAL, TILE_MUD, TILE_ICE, TILE_CACTUS,
    TILE_BEDROCK, TILE_FARMLAND, TILE_WHEAT, TILE_WALL, TILE_PLANKS, TILE_CHEST,
}

LIGHT_TILES = {TILE_TORCH, TILE_CAMPFIRE, TILE_LAVA}

TILE_DROPS = {
    TILE_GRASS: "plant", TILE_DIRT: "stone", TILE_STONE: "stone", TILE_SAND: "stone",
    TILE_SNOW: "plant", TILE_WOOD: "wood", TILE_COAL: "coal", TILE_IRON: "iron",
    TILE_GOLD: "gold", TILE_DIAMOND: "diamond", TILE_CRYSTAL: "crystal", TILE_MUD: "plant",
    TILE_ICE: "water", TILE_CACTUS: "plant", TILE_WATER: "water", TILE_WHEAT: "wheat",
    TILE_WALL: "stone", TILE_PLANKS: "wood",
}

BIOME_DEFS = {
    "forest": {
        "surface": TILE_GRASS, "ore": TILE_COAL,
        "enemies": ["rabbit", "deer", "boar", "wolf", "zombie"],
        "weather": ["rain", "fog", "clear"],
        "structure": "cabin",
    },
    "desert": {
        "surface": TILE_SAND, "ore": TILE_GOLD,
        "enemies": ["scorpion", "bandit", "sand_wraith"],
        "weather": ["clear", "sandstorm"],
        "structure": "ruins",
    },
    "snow": {
        "surface": TILE_SNOW, "ore": TILE_IRON,
        "enemies": ["ice_wolf", "frost_spider", "skeleton"],
        "weather": ["snow", "fog", "clear"],
        "structure": "igloo",
    },
    "jungle": {
        "surface": TILE_MUD, "ore": TILE_COAL,
        "enemies": ["bird", "snake", "jungle_spider", "goblin"],
        "weather": ["rain", "storm", "clear"],
        "structure": "temple",
    },
    "swamp": {
        "surface": TILE_MUD, "ore": TILE_CRYSTAL,
        "enemies": ["green_slime", "swamp_zombie", "spider"],
        "weather": ["fog", "rain", "clear"],
        "structure": "hut",
    },
    "mountains": {
        "surface": TILE_STONE, "ore": TILE_DIAMOND,
        "enemies": ["mountain_goat", "rock_troll", "cave_beast"],
        "weather": ["snow", "clear"],
        "structure": "mine",
    },
    "ocean": {
        "surface": TILE_WATER, "ore": TILE_GOLD,
        "enemies": ["sea_serpent", "pirate"],
        "weather": ["rain", "storm", "clear"],
        "structure": "dock",
    },
    "volcanic": {
        "surface": TILE_STONE, "ore": TILE_GOLD,
        "enemies": ["lava_elemental", "fire_drake", "dark_knight"],
        "weather": ["clear", "storm"],
        "structure": "shrine",
    },
}

ITEMS = {
    "wood": {"stack": 99}, "stone": {"stack": 99}, "coal": {"stack": 99},
    "iron": {"stack": 99}, "gold": {"stack": 99}, "diamond": {"stack": 99},
    "crystal": {"stack": 20}, "plant": {"stack": 99}, "water": {"stack": 50},
    "wheat": {"stack": 99, "hunger": 15}, "corn": {"stack": 99, "hunger": 25},
    "berry": {"stack": 99, "hunger": 10, "health": 5},
    "food": {"stack": 20, "health": 20, "hunger": 30},
    "drink": {"stack": 20, "thirst": 40},
    "coin": {"stack": 9999},
    "leather": {"stack": 99},
    "seed_wheat": {"stack": 99}, "seed_corn": {"stack": 99}, "seed_berry": {"stack": 99},
    "torch": {"stack": 99, "place": TILE_TORCH},
    "campfire": {"stack": 20, "place": TILE_CAMPFIRE},
    "axe": {"stack": 1, "tool": "axe", "speed": 1.3, "damage": 4, "durability": 80},
    "pickaxe": {"stack": 1, "tool": "pick", "speed": 1.2, "damage": 3, "durability": 80},
    "hammer": {"stack": 1, "tool": "build", "speed": 1.0, "damage": 5, "durability": 90},
    "shovel": {"stack": 1, "tool": "dig", "speed": 1.4, "damage": 2, "durability": 70},
    "fishing_rod": {"stack": 1, "tool": "fish", "durability": 60},
    "sword": {"stack": 1, "weapon": True, "damage": 12, "speed": 0.35, "crit": 0.1, "durability": 90},
    "spear": {"stack": 1, "weapon": True, "damage": 10, "speed": 0.45, "crit": 0.08, "durability": 75},
    "bow": {"stack": 1, "weapon": True, "damage": 9, "speed": 0.5, "crit": 0.15, "durability": 70},
    "crossbow": {"stack": 1, "weapon": True, "damage": 14, "speed": 0.7, "crit": 0.12, "durability": 80},
    "staff": {"stack": 1, "weapon": True, "damage": 16, "speed": 0.6, "crit": 0.2, "durability": 50},
    "leather_armor": {"stack": 1, "armor": 3},
    "iron_armor": {"stack": 1, "armor": 8},
    "gold_armor": {"stack": 1, "armor": 6},
    "diamond_armor": {"stack": 1, "armor": 14},
    "mythic_armor": {"stack": 1, "armor": 22},
    "workbench": {"stack": 5, "place": TILE_CHEST},
    "furnace": {"stack": 5},
    "bed": {"stack": 1},
    "chest": {"stack": 5, "place": TILE_CHEST},
    "wall": {"stack": 99, "place": TILE_WALL},
    "planks": {"stack": 99, "place": TILE_PLANKS},
}

CRAFTING = {
    ("wood", 4): ("workbench", 1),
    ("stone", 6): ("furnace", 1),
    ("wood", 2, "stone", 2): ("axe", 1),
    ("wood", 2, "stone", 2, "iron", 1): ("pickaxe", 1),
    ("wood", 2, "stone", 1): ("shovel", 1),
    ("wood", 3, "stone", 2): ("hammer", 1),
    ("wood", 2, "plant", 1): ("fishing_rod", 1),
    ("wood", 1, "coal", 1): ("torch", 4),
    ("wood", 3, "coal", 2): ("campfire", 1),
    ("wood", 4, "plant", 4): ("bed", 1),
    ("wood", 2, "iron", 1): ("sword", 1),
    ("wood", 3, "iron", 1): ("spear", 1),
    ("wood", 2, "iron", 2): ("bow", 1),
    ("wood", 2, "iron", 3): ("crossbow", 1),
    ("crystal", 2, "wood", 2): ("staff", 1),
    ("plant", 3): ("food", 2),
    ("water", 1): ("drink", 1),
    ("wood", 1, "stone", 1): ("chest", 1),
    ("wood", 2): ("planks", 4),
    ("stone", 4): ("wall", 4),
    ("plant", 2): ("seed_wheat", 2),
    ("plant", 1, "berry", 1): ("seed_berry", 2),
    ("leather", 4): ("leather_armor", 1),
    ("iron", 8, "leather", 2): ("iron_armor", 1),
    ("gold", 6, "leather", 2): ("gold_armor", 1),
    ("diamond", 8, "iron", 4): ("diamond_armor", 1),
    ("diamond", 4, "crystal", 4, "gold", 4): ("mythic_armor", 1),
}

CRAFT_KEYS = {
    "workbench": ("wood", 4), "axe": ("wood", 2, "stone", 2),
    "pickaxe": ("wood", 2, "stone", 2, "iron", 1), "shovel": ("wood", 2, "stone", 1),
    "torch": ("wood", 1, "coal", 1), "campfire": ("wood", 3, "coal", 2),
    "sword": ("wood", 2, "iron", 1), "spear": ("wood", 3, "iron", 1),
    "bow": ("wood", 2, "iron", 2), "food": ("plant", 3),
    "planks": ("wood", 2), "wall": ("stone", 4),
    "seed_wheat": ("plant", 2), "fishing_rod": ("wood", 2, "plant", 1),
}

ENEMY_DEFS = {
    "rabbit": {"hp": 10, "spd": 100, "dmg": 0, "color": (200, 200, 200), "disp": "passive", "xp": 5},
    "deer": {"hp": 25, "spd": 90, "dmg": 0, "color": (160, 120, 80), "disp": "passive", "xp": 10},
    "bird": {"hp": 8, "spd": 120, "dmg": 0, "color": (100, 150, 200), "disp": "passive", "xp": 3},
    "boar": {"hp": 40, "spd": 80, "dmg": 8, "color": (130, 80, 40), "disp": "neutral", "xp": 15},
    "wolf": {"hp": 35, "spd": 95, "dmg": 10, "color": (180, 180, 180), "disp": "neutral", "xp": 18},
    "zombie": {"hp": 45, "spd": 55, "dmg": 9, "color": (80, 120, 70), "disp": "hostile", "xp": 20},
    "skeleton": {"hp": 30, "spd": 70, "dmg": 11, "color": (220, 220, 200), "disp": "hostile", "xp": 22},
    "spider": {"hp": 28, "spd": 85, "dmg": 8, "color": (60, 40, 40), "disp": "hostile", "xp": 16},
    "bandit": {"hp": 50, "spd": 75, "dmg": 12, "color": (140, 90, 60), "disp": "hostile", "xp": 25},
    "goblin": {"hp": 32, "spd": 90, "dmg": 7, "color": (80, 140, 60), "disp": "hostile", "xp": 14},
    "scorpion": {"hp": 30, "spd": 65, "dmg": 9, "color": (120, 90, 25), "disp": "hostile", "xp": 18},
    "sand_wraith": {"hp": 38, "spd": 80, "dmg": 10, "color": (210, 200, 160), "disp": "hostile", "xp": 20},
    "ice_wolf": {"hp": 42, "spd": 90, "dmg": 11, "color": (200, 230, 250), "disp": "hostile", "xp": 22},
    "frost_spider": {"hp": 35, "spd": 75, "dmg": 9, "color": (140, 180, 210), "disp": "hostile", "xp": 20},
    "jungle_spider": {"hp": 34, "spd": 80, "dmg": 9, "color": (80, 40, 40), "disp": "hostile", "xp": 18},
    "snake": {"hp": 25, "spd": 100, "dmg": 8, "color": (90, 140, 60), "disp": "neutral", "xp": 12},
    "swamp_zombie": {"hp": 48, "spd": 50, "dmg": 10, "color": (40, 90, 40), "disp": "hostile", "xp": 22},
    "green_slime": {"hp": 22, "spd": 45, "dmg": 6, "color": (50, 160, 70), "disp": "hostile", "xp": 10},
    "mountain_goat": {"hp": 30, "spd": 85, "dmg": 5, "color": (200, 200, 200), "disp": "neutral", "xp": 12},
    "rock_troll": {"hp": 70, "spd": 45, "dmg": 15, "color": (110, 90, 80), "disp": "hostile", "xp": 35},
    "sea_serpent": {"hp": 55, "spd": 60, "dmg": 13, "color": (30, 90, 140), "disp": "hostile", "xp": 30},
    "pirate": {"hp": 45, "spd": 70, "dmg": 11, "color": (120, 80, 60), "disp": "hostile", "xp": 25},
    "lava_elemental": {"hp": 60, "spd": 55, "dmg": 14, "color": (220, 100, 30), "disp": "hostile", "xp": 35},
    "fire_drake": {"hp": 65, "spd": 80, "dmg": 16, "color": (180, 40, 20), "disp": "hostile", "xp": 40},
    "giant_spider": {"hp": 120, "spd": 70, "dmg": 18, "color": (40, 20, 20), "disp": "elite", "xp": 80},
    "dark_knight": {"hp": 150, "spd": 65, "dmg": 20, "color": (50, 50, 80), "disp": "elite", "xp": 100},
    "cave_beast": {"hp": 130, "spd": 55, "dmg": 22, "color": (80, 60, 50), "disp": "elite", "xp": 90},
}

BOSSES = [
    {"name": "Forest Guardian", "hp": 250, "dmg": 16, "loot": ("crystal", 3)},
    {"name": "Giant Worm", "hp": 300, "dmg": 18, "loot": ("diamond", 2)},
    {"name": "Ice Titan", "hp": 280, "dmg": 17, "loot": ("iron", 10)},
    {"name": "Desert Colossus", "hp": 320, "dmg": 20, "loot": ("gold", 8)},
    {"name": "Volcano Dragon", "hp": 400, "dmg": 22, "loot": ("diamond", 4)},
    {"name": "Ancient Golem", "hp": 350, "dmg": 19, "loot": ("stone", 20)},
    {"name": "Sea Serpent", "hp": 290, "dmg": 18, "loot": ("gold", 6)},
    {"name": "Shadow King", "hp": 380, "dmg": 21, "loot": ("crystal", 5)},
    {"name": "Crystal Queen", "hp": 340, "dmg": 20, "loot": ("crystal", 8)},
    {"name": "World Destroyer", "hp": 500, "dmg": 28, "loot": ("mythic_armor", 1)},
]

SKILL_TREES = {
    "combat": ["+5 dmg", "+10 dmg", "+crit", "+speed", "combo x2"],
    "survival": ["+20 HP", "+hunger resist", "+thirst resist", "+temp resist", "regen"],
    "crafting": ["+craft speed", "+2 output", "cheap craft", "durability+", "master craft"],
    "farming": ["+grow speed", "+harvest", "auto-water", "2x crop", "animal friend"],
    "exploration": ["+speed", "+vision", "treasure sense", "cave map", "biome bonus"],
}

WEATHER_TYPES = ["clear", "rain", "snow", "storm", "fog", "sandstorm"]

QUEST_TEMPLATES = [
    {"id": "gather_wood", "type": "gather", "item": "wood", "count": 10,
     "reward_xp": 30, "reward_coins": 5, "desc": "Gather 10 wood"},
    {"id": "gather_stone", "type": "gather", "item": "stone", "count": 15,
     "reward_xp": 35, "reward_coins": 8, "desc": "Gather 15 stone"},
    {"id": "hunt_wolf", "type": "kill", "enemy": "wolf", "count": 3,
     "reward_xp": 50, "reward_coins": 15, "desc": "Hunt 3 wolves"},
    {"id": "hunt_zombie", "type": "kill", "enemy": "zombie", "count": 5,
     "reward_xp": 60, "reward_coins": 20, "desc": "Slay 5 zombies"},
    {"id": "craft_axe", "type": "craft", "item": "axe", "count": 1,
     "reward_xp": 40, "reward_coins": 10, "desc": "Craft an axe"},
    {"id": "craft_sword", "type": "craft", "item": "sword", "count": 1,
     "reward_xp": 55, "reward_coins": 15, "desc": "Forge a sword"},
    {"id": "explore_desert", "type": "explore", "biome": "desert",
     "reward_xp": 45, "reward_coins": 12, "desc": "Explore the desert"},
    {"id": "explore_snow", "type": "explore", "biome": "snow",
     "reward_xp": 45, "reward_coins": 12, "desc": "Explore the snow biome"},
    {"id": "defeat_boss", "type": "boss", "count": 1,
     "reward_xp": 200, "reward_coins": 100, "desc": "Defeat a boss"},
    {"id": "farm_wheat", "type": "gather", "item": "wheat", "count": 5,
     "reward_xp": 35, "reward_coins": 10, "desc": "Harvest 5 wheat"},
]

TRADE_OFFERS = [
    ("sell", "wood", 5, "coin", 3),
    ("sell", "stone", 8, "coin", 4),
    ("sell", "iron", 3, "coin", 10),
    ("buy", "food", 2, "coin", 5),
    ("buy", "seed_wheat", 3, "coin", 4),
    ("buy", "torch", 4, "coin", 3),
]

# 100 achievements
ACHIEVEMENTS = {
    "first_day": ("First Day Survived", "Complete a full day/night cycle"),
    "first_craft": ("First Craft", "Craft your first item"),
    "first_kill": ("First Blood", "Defeat your first enemy"),
    "first_boss": ("Boss Slayer", "Defeat a boss"),
    "build_house": ("Home Sweet Home", "Place 20 blocks"),
    "reach_level_5": ("Apprentice", "Reach level 5"),
    "reach_level_10": ("Survivor", "Reach level 10"),
    "reach_level_25": ("Veteran", "Reach level 25"),
    "reach_level_50": ("Legend", "Reach level 50"),
    "explore_all_biomes": ("World Traveler", "Visit every biome"),
    "full_armor": ("Fully Equipped", "Wear diamond or mythic armor"),
    "master_farmer": ("Green Thumb", "Harvest 20 crops"),
    "rich": ("Wealthy", "Collect 100 coins"),
    "hard_mode": ("Hard Mode", "Defeat the World Destroyer"),
}

_biome_ids = ["forest", "desert", "snow", "jungle", "swamp", "mountains", "ocean", "volcanic"]
for i, b in enumerate(_biome_ids):
    ACHIEVEMENTS[f"visit_{b}"] = (f"Visit {b.title()}", f"Enter the {b} biome")

for n in (10, 25, 50, 100, 250, 500):
    ACHIEVEMENTS[f"mine_{n}"] = (f"Miner {n}", f"Mine {n} blocks")
    ACHIEVEMENTS[f"kill_{n}"] = (f"Slayer {n}", f"Defeat {n} enemies")

for n in (1, 5, 10, 25):
    ACHIEVEMENTS[f"craft_{n}"] = (f"Crafter {n}", f"Craft {n} items")

for n in (1, 3, 5, 10):
    ACHIEVEMENTS[f"boss_{n}"] = (f"Boss Hunter {n}", f"Defeat {n} bosses")

for n in range(1, 21):
    ACHIEVEMENTS[f"quest_{n}"] = (f"Quest {n}", f"Complete {n} quests")

for item in ("wood", "stone", "iron", "gold", "diamond", "crystal"):
    ACHIEVEMENTS[f"collect_{item}"] = (f"Stockpile {item}", f"Gather 50 {item}")

for w in ("sword", "bow", "spear", "staff"):
    ACHIEVEMENTS[f"wield_{w}"] = (f"Wield {w.title()}", f"Craft a {w}")

# Pad to 100+
while len(ACHIEVEMENTS) < 100:
    idx = len(ACHIEVEMENTS)
    ACHIEVEMENTS[f"milestone_{idx}"] = (f"Milestone {idx}", f"Reach survival milestone {idx}")
