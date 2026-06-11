"""Ultimate 2D Survival - Python/Pygame"""
import sys
import random
import math
import time

try:
    import pygame
except ImportError:
    try:
        import pygame_ce as pygame
    except ImportError:
        print("Pygame is required. Install with: python -m pip install pygame-ce")
        sys.exit(1)

from game_data import (
    TILE_EMPTY, TILE_GRASS, TILE_DIRT, TILE_STONE, TILE_SAND, TILE_SNOW, TILE_WATER,
    TILE_LAVA, TILE_WOOD, TILE_COAL, TILE_IRON, TILE_GOLD, TILE_DIAMOND, TILE_CRYSTAL,
    TILE_MUD, TILE_ICE, TILE_CACTUS, TILE_BEDROCK, TILE_FARMLAND, TILE_WHEAT,
    TILE_TORCH, TILE_CAMPFIRE, TILE_WALL, TILE_PLANKS, TILE_CHEST,
    TILE_COLORS, SOLID_TILES, LIGHT_TILES, TILE_DROPS, BIOME_DEFS, ITEMS, CRAFTING,
    CRAFT_KEYS, ENEMY_DEFS, BOSSES, SKILL_TREES, WEATHER_TYPES, QUEST_TEMPLATES,
    TRADE_OFFERS, ACHIEVEMENTS,
)

pygame.init()

SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 768
TILE_SIZE = 32
WORLD_WIDTH = 220
WORLD_HEIGHT = 80
GRAVITY = 0.8
MAX_FALL_SPEED = 20
DAY_LENGTH = 120


# ---------------------------------------------------------------------------
# Utility systems
# ---------------------------------------------------------------------------

class Particle:
    __slots__ = ("x", "y", "vx", "vy", "color", "life", "size")

    def __init__(self, x, y, vx, vy, color, life=0.6, size=3):
        self.x, self.y, self.vx, self.vy = x, y, vx, vy
        self.color, self.life, self.size = color, life, size

    def update(self, dt):
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.life -= dt
        return self.life > 0


class ParticleSystem:
    def __init__(self):
        self.particles = []

    def emit(self, x, y, color, count=6, spread=40):
        for _ in range(count):
            a = random.uniform(0, math.tau)
            s = random.uniform(20, spread)
            self.particles.append(Particle(
                x, y, math.cos(a) * s, math.sin(a) * s, color,
                life=random.uniform(0.3, 0.8), size=random.randint(2, 5)))

    def update(self, dt):
        self.particles = [p for p in self.particles if p.update(dt)]

    def draw(self, surf, cam):
        for p in self.particles:
            sx = int(p.x - cam.x)
            sy = int(p.y - cam.y)
            if 0 <= sx < SCREEN_WIDTH and 0 <= sy < SCREEN_HEIGHT:
                pygame.draw.circle(surf, p.color, (sx, sy), p.size)


class AchievementManager:
    def __init__(self):
        self.unlocked = set()
        self.popup = None
        self.popup_timer = 0

    def unlock(self, aid, game):
        if aid in self.unlocked or aid not in ACHIEVEMENTS:
            return
        self.unlocked.add(aid)
        name, _ = ACHIEVEMENTS[aid]
        self.popup = f"Achievement: {name}"
        self.popup_timer = 3.0
        game.player.inv.add_item("coin", 2)

    def check(self, game):
        p = game.player
        if game.days_survived >= 1:
            self.unlock("first_day", game)
        if p.level >= 5:
            self.unlock("reach_level_5", game)
        if p.level >= 10:
            self.unlock("reach_level_10", game)
        if p.level >= 25:
            self.unlock("reach_level_25", game)
        if p.level >= 50:
            self.unlock("reach_level_50", game)
        if len(p.biomes_visited) >= len(BIOME_DEFS):
            self.unlock("explore_all_biomes", game)
        if p.inv.count("coin") >= 100:
            self.unlock("rich", game)
        if p.blocks_placed >= 20:
            self.unlock("build_house", game)
        if p.crops_harvested >= 20:
            self.unlock("master_farmer", game)
        if p.armor in ("diamond_armor", "mythic_armor"):
            self.unlock("full_armor", game)
        for b in p.biomes_visited:
            self.unlock(f"visit_{b}", game)
        for n, aid in [(10, "mine_10"), (50, "mine_50"), (100, "mine_100")]:
            if p.blocks_mined >= n:
                self.unlock(aid, game)
        for n, aid in [(10, "kill_10"), (50, "kill_50"), (100, "kill_100")]:
            if p.kills >= n:
                self.unlock(aid, game)

    def update(self, dt):
        if self.popup_timer > 0:
            self.popup_timer -= dt


class QuestManager:
    def __init__(self):
        self.active = None
        self.completed = set()
        self.progress = {}
        self.kill_counts = {}

    def offer(self, template):
        if template["id"] in self.completed or self.active:
            return
        self.active = dict(template)
        self.progress = {"gathered": 0, "killed": 0, "crafted": 0, "bosses": 0}
        if template["type"] == "kill":
            self.progress["killed"] = self.kill_counts.get(template.get("enemy", ""), 0)

    def on_gather(self, item_id):
        if not self.active or self.active["type"] != "gather":
            return
        if self.active.get("item") == item_id:
            self.progress["gathered"] += 1

    on_harvest = on_gather

    def on_kill(self, etype):
        self.kill_counts[etype] = self.kill_counts.get(etype, 0) + 1
        if not self.active or self.active["type"] != "kill":
            return
        if self.active.get("enemy") == etype:
            self.progress["killed"] = self.kill_counts[etype]

    def on_craft(self, item_id):
        if not self.active or self.active["type"] != "craft":
            return
        if self.active.get("item") == item_id:
            self.progress["crafted"] += 1

    def on_boss(self):
        if self.active and self.active["type"] == "boss":
            self.progress["bosses"] += 1

    def on_explore(self, biome):
        if self.active and self.active["type"] == "explore":
            if self.active.get("biome") == biome:
                self.progress["explored"] = True

    def is_done(self):
        if not self.active:
            return False
        q = self.active
        if q["type"] == "gather":
            return self.progress["gathered"] >= q["count"]
        if q["type"] == "kill":
            return self.progress["killed"] >= q["count"]
        if q["type"] == "craft":
            return self.progress["crafted"] >= q["count"]
        if q["type"] == "explore":
            return self.progress.get("explored", False)
        if q["type"] == "boss":
            return self.progress["bosses"] >= q["count"]
        return False

    def complete(self, player, achievements):
        if not self.active:
            return None
        q = self.active
        self.completed.add(q["id"])
        player.xp += q.get("reward_xp", 20)
        player.inv.add_item("coin", q.get("reward_coins", 5))
        player.quests_done += 1
        achievements.unlock(f"quest_{min(player.quests_done, 20)}", player._game_ref)
        msg = f"Quest complete: {q['desc']}"
        self.active = None
        self.progress = {}
        return msg


class SkillManager:
    def __init__(self):
        self.points = 0
        self.levels = {k: 0 for k in SKILL_TREES}

    def add_point(self):
        self.points += 1

    def upgrade(self, tree):
        if self.points <= 0 or tree not in SKILL_TREES:
            return False
        if self.levels[tree] >= len(SKILL_TREES[tree]):
            return False
        self.levels[tree] += 1
        self.points -= 1
        return True

    def bonus(self, tree):
        return self.levels.get(tree, 0)


class WeatherManager:
    def __init__(self):
        self.weather = "clear"
        self.timer = 30.0
        self.intensity = 0.5

    def update(self, dt, biome):
        self.timer -= dt
        if self.timer <= 0:
            options = BIOME_DEFS.get(biome, {}).get("weather", ["clear"])
            self.weather = random.choice(options)
            self.timer = random.uniform(25, 60)
            self.intensity = random.uniform(0.3, 1.0)

    def movement_mod(self):
        if self.weather == "sandstorm":
            return 0.7
        if self.weather in ("storm", "snow"):
            return 0.85
        return 1.0

    def visibility(self, is_night):
        v = 1.0
        if is_night:
            v -= 0.45
        if self.weather == "fog":
            v -= 0.35 * self.intensity
        elif self.weather in ("rain", "storm"):
            v -= 0.15 * self.intensity
        elif self.weather == "sandstorm":
            v -= 0.25 * self.intensity
        return max(0.15, v)


class Inventory:
    def __init__(self, size=36):
        self.slots = [None] * size
        self.hotbar = 0

    def add_item(self, item_id, amount=1):
        if item_id not in ITEMS:
            return False
        limit = ITEMS[item_id]["stack"]
        for i, slot in enumerate(self.slots):
            if slot and slot[0] == item_id and slot[1] < limit:
                take = min(limit - slot[1], amount)
                self.slots[i] = (item_id, slot[1] + take)
                amount -= take
                if amount <= 0:
                    return True
        for i, slot in enumerate(self.slots):
            if not slot:
                put = min(amount, limit)
                self.slots[i] = (item_id, put)
                amount -= put
                if amount <= 0:
                    return True
        return False

    def remove_item(self, item_id, amount=1):
        if self.count(item_id) < amount:
            return False
        remaining = amount
        for i, slot in enumerate(self.slots):
            if remaining <= 0:
                break
            if slot and slot[0] == item_id:
                take = min(slot[1], remaining)
                if slot[1] > take:
                    self.slots[i] = (item_id, slot[1] - take)
                else:
                    self.slots[i] = None
                remaining -= take
        return remaining <= 0

    def count(self, item_id):
        return sum(s[1] for s in self.slots if s and s[0] == item_id)

    def hotbar_item(self):
        idx = self.hotbar
        if 0 <= idx < 9 and self.slots[idx]:
            return self.slots[idx][0]
        return None


class Camera:
    def __init__(self, w, h):
        self.x = self.y = 0
        self.w, self.h = w, h

    def apply(self, rect):
        return pygame.Rect(rect.x - self.x, rect.y - self.y, rect.w, rect.h)

    def update(self, target):
        self.x = target.centerx - self.w // 2
        self.y = target.centery - self.h // 2
        self.x = max(0, min(self.x, WORLD_WIDTH * TILE_SIZE - self.w))
        self.y = max(0, min(self.y, WORLD_HEIGHT * TILE_SIZE - self.h))

    def screen_to_tile(self, mouse_pos):
        return (int((mouse_pos[0] + self.x) // TILE_SIZE),
                int((mouse_pos[1] + self.y) // TILE_SIZE))

    def screen_to_world(self, mouse_pos):
        return mouse_pos[0] + self.x, mouse_pos[1] + self.y


class World:
    def __init__(self):
        self.seed = random.randint(0, 999999)
        self.rng = random.Random(self.seed)
        self.tiles = [[TILE_EMPTY] * WORLD_HEIGHT for _ in range(WORLD_WIDTH)]
        self.biomes = ["forest"] * WORLD_WIDTH
        self.crops = {}
        self.structures = []
        self.chests = {}
        self.villages = []
        self.generate()

    def generate_noise(self, scale, offset=0):
        vals = [self.rng.random() for _ in range(WORLD_WIDTH)]
        smooth = []
        for i in range(WORLD_WIDTH):
            left = vals[i - 1] if i > 0 else vals[i]
            right = vals[i + 1] if i < WORLD_WIDTH - 1 else vals[i]
            smooth.append((left + vals[i] + right) / 3)
        return [min(1.0, max(0.0, v * scale + offset)) for v in smooth]

    def biome_at(self, heat, moisture):
        if heat < 0.25:
            return "snow"
        if heat > 0.75 and moisture < 0.35:
            return "desert"
        if moisture > 0.7 and heat > 0.5:
            return "jungle"
        if moisture > 0.5 and heat < 0.5:
            return "swamp"
        if heat > 0.8:
            return "volcanic"
        if heat < 0.4 and moisture < 0.5:
            return "mountains"
        if moisture > 0.65:
            return "ocean"
        return "forest"

    def carve_cave(self, cx, cy, radius):
        for x in range(max(0, cx - radius), min(WORLD_WIDTH, cx + radius)):
            for y in range(max(0, cy - radius), min(WORLD_HEIGHT, cy + radius)):
                if (x - cx) ** 2 + (y - cy) ** 2 < radius ** 2:
                    if self.tiles[x][y] not in (TILE_BEDROCK, TILE_LAVA):
                        self.tiles[x][y] = TILE_EMPTY

    def place_structure(self, x, elev, stype):
        if stype == "cabin":
            for dx in range(4):
                for dy in range(3):
                    tx, ty = x + dx, elev - 1 - dy
                    if 0 <= tx < WORLD_WIDTH and ty >= 0:
                        self.tiles[tx][ty] = TILE_WOOD if dy < 2 else TILE_PLANKS
            self.villages.append((x + 2, elev - 1))
        elif stype == "ruins":
            for dx in range(3):
                tx, ty = x + dx, elev
                if 0 <= tx < WORLD_WIDTH:
                    self.tiles[tx][ty] = TILE_STONE
        elif stype == "temple":
            for dx in range(5):
                tx = x + dx
                if 0 <= tx < WORLD_WIDTH and elev > 2:
                    self.tiles[tx][elev] = TILE_STONE
                    self.tiles[tx][elev - 1] = TILE_STONE
                    self.tiles[tx][elev - 2] = TILE_GOLD if dx == 2 else TILE_STONE
        elif stype in ("hut", "igloo", "mine", "dock", "shrine"):
            for dx in range(3):
                tx, ty = x + dx, elev
                if 0 <= tx < WORLD_WIDTH:
                    tile = TILE_SNOW if stype == "igloo" else TILE_STONE if stype == "shrine" else TILE_WOOD
                    self.tiles[tx][ty] = tile
            if stype == "dock":
                for dx in range(3):
                    tx = x + dx
                    if 0 <= tx < WORLD_WIDTH:
                        self.tiles[tx][elev + 1] = TILE_WOOD
        self.structures.append((x, elev, stype))

    def generate(self):
        heat = self.generate_noise(1.0)
        moisture = self.generate_noise(1.0)
        terrain = self.generate_noise(0.9, -0.15)
        cave_cols = set(self.rng.sample(range(10, WORLD_WIDTH - 10), 18))

        for x in range(WORLD_WIDTH):
            self.biomes[x] = self.biome_at(heat[x], moisture[x])
            surface = BIOME_DEFS[self.biomes[x]]["surface"]
            elev = int(WORLD_HEIGHT * (0.35 + terrain[x] * 0.25))
            elev = min(WORLD_HEIGHT - 10, max(10, elev))

            for y in range(WORLD_HEIGHT):
                if y < elev:
                    self.tiles[x][y] = TILE_EMPTY
                elif y == elev:
                    self.tiles[x][y] = surface
                elif y < elev + 4:
                    self.tiles[x][y] = TILE_SNOW if self.biomes[x] == "snow" else TILE_DIRT
                elif y < elev + 12:
                    self.tiles[x][y] = TILE_STONE
                elif y < elev + 18:
                    ore = BIOME_DEFS[self.biomes[x]]["ore"]
                    self.tiles[x][y] = self.rng.choice([TILE_STONE, ore, ore, TILE_DIRT])
                else:
                    self.tiles[x][y] = self.rng.choice(
                        [TILE_STONE, TILE_IRON, TILE_GOLD, TILE_DIAMOND, TILE_CRYSTAL])

            biome = self.biomes[x]
            if biome == "desert" and self.rng.random() < 0.06 and elev > 0:
                self.tiles[x][elev - 1] = TILE_CACTUS
            elif biome in ("forest", "jungle") and self.rng.random() < 0.12:
                for h in range(1, self.rng.randint(3, 5)):
                    if elev - h >= 0:
                        self.tiles[x][elev - h] = TILE_WOOD
            elif biome == "ocean":
                for y in range(elev, min(WORLD_HEIGHT, elev + 8)):
                    self.tiles[x][y] = TILE_WATER
            elif biome == "volcanic" and self.rng.random() < 0.04:
                for y in range(max(0, elev - 2), min(WORLD_HEIGHT, elev + 3)):
                    if self.rng.random() < 0.5:
                        self.tiles[x][y] = TILE_LAVA

            if x in cave_cols:
                self.carve_cave(x, elev + self.rng.randint(8, 20), self.rng.randint(3, 6))

            if self.rng.random() < 0.02 and biome not in ("ocean", "volcanic"):
                stype = BIOME_DEFS[biome]["structure"]
                self.place_structure(x, elev, stype)

    def tile_at(self, x, y):
        if x < 0 or x >= WORLD_WIDTH or y < 0 or y >= WORLD_HEIGHT:
            return TILE_BEDROCK
        return self.tiles[x][y]

    def destroy_tile(self, x, y):
        if 0 <= x < WORLD_WIDTH and 0 <= y < WORLD_HEIGHT:
            tile = self.tiles[x][y]
            if tile == TILE_WATER:
                return TILE_WATER
            if tile == TILE_WHEAT and (x, y) in self.crops:
                del self.crops[(x, y)]
            if tile not in (TILE_EMPTY, TILE_LAVA, TILE_BEDROCK):
                self.tiles[x][y] = TILE_EMPTY
                return tile
        return None

    def place_tile(self, x, y, tile):
        if 0 <= x < WORLD_WIDTH and 0 <= y < WORLD_HEIGHT and self.tiles[x][y] == TILE_EMPTY:
            self.tiles[x][y] = tile
            return True
        return False

    def plant_crop(self, x, y, seed):
        if self.tiles[x][y] in (TILE_GRASS, TILE_DIRT, TILE_FARMLAND):
            self.tiles[x][y] = TILE_FARMLAND
            self.crops[(x, y)] = {"seed": seed, "growth": 0.0, "watered": False}
            return True
        if self.tiles[x][y] == TILE_FARMLAND and (x, y) not in self.crops:
            self.crops[(x, y)] = {"seed": seed, "growth": 0.0, "watered": False}
            return True
        return False

    def update_crops(self, dt, weather):
        rate = 4.0 if weather in ("rain", "storm") else 2.0
        for pos, crop in list(self.crops.items()):
            crop["growth"] += rate * dt
            if crop["growth"] >= 100:
                x, y = pos
                self.tiles[x][y] = TILE_WHEAT

    def surface_at(self, x):
        for y in range(WORLD_HEIGHT):
            if self.tiles[x][y] != TILE_EMPTY:
                return y
        return WORLD_HEIGHT - 1

    def safe_spawn_x(self, preferred=None):
        start = preferred if preferred is not None else WORLD_WIDTH // 4
        for offset in range(WORLD_WIDTH):
            for x in (start + offset, start - offset):
                if 0 <= x < WORLD_WIDTH:
                    biome = self.biomes[x]
                    if biome in ("ocean", "volcanic"):
                        continue
                    surf_y = self.surface_at(x)
                    tile = self.tile_at(x, surf_y)
                    if tile in SOLID_TILES and tile not in (TILE_WATER, TILE_LAVA, TILE_CACTUS):
                        return x, surf_y
        x = max(0, min(WORLD_WIDTH - 1, start))
        return x, self.surface_at(x)

    def light_sources(self, left, right, top, bottom):
        sources = []
        for x in range(left, right):
            for y in range(top, bottom):
                if self.tiles[x][y] in LIGHT_TILES:
                    sources.append((x * TILE_SIZE + TILE_SIZE // 2, y * TILE_SIZE + TILE_SIZE // 2, 90))
        return sources


# ---------------------------------------------------------------------------
# Entities
# ---------------------------------------------------------------------------

class Actor:
    def __init__(self, x, y, w, h, color):
        self.rect = pygame.Rect(x, y, w, h)
        self.vel = pygame.math.Vector2(0, 0)
        self.on_ground = False
        self.health = 100
        self.color = color

    def apply_gravity(self):
        self.vel.y = min(MAX_FALL_SPEED, self.vel.y + GRAVITY)

    def move(self, dx, dy, world):
        self.on_ground = False
        self.rect.x += dx
        self.collide(dx, 0, world)
        self.rect.y += dy
        self.collide(0, dy, world)

    def collide(self, dx, dy, world):
        for x in range(int(self.rect.left // TILE_SIZE), int(math.ceil(self.rect.right / TILE_SIZE))):
            for y in range(int(self.rect.top // TILE_SIZE), int(math.ceil(self.rect.bottom / TILE_SIZE))):
                if 0 <= x < WORLD_WIDTH and 0 <= y < WORLD_HEIGHT and world.tiles[x][y] in SOLID_TILES:
                    tr = pygame.Rect(x * TILE_SIZE, y * TILE_SIZE, TILE_SIZE, TILE_SIZE)
                    if self.rect.colliderect(tr):
                        if dx > 0:
                            self.rect.right = tr.left
                            self.vel.x = 0
                        if dx < 0:
                            self.rect.left = tr.right
                            self.vel.x = 0
                        if dy > 0:
                            if isinstance(self, Player) and self.vel.y > 14:
                                if not getattr(self, "_fall_dmg", False):
                                    dmg = int((self.vel.y - 12) * 2)
                                    self.health = max(0, self.health - dmg)
                                    self._fall_dmg = True
                            self.rect.bottom = tr.top
                            self.on_ground = True
                            self.vel.y = 0
                        if dy < 0:
                            self.rect.top = tr.bottom
                            self.vel.y = 0


class Player(Actor):
    def __init__(self, world, game_ref):
        sx, sy = world.safe_spawn_x(WORLD_WIDTH // 4)
        super().__init__(sx * TILE_SIZE, sy * TILE_SIZE - TILE_SIZE * 2,
                         TILE_SIZE - 6, TILE_SIZE * 2 - 6, (200, 200, 60))
        self._game_ref = game_ref
        self.world = world
        self.inv = Inventory()
        self.skills = SkillManager()
        self.max_health = 100
        self.hunger = 100
        self.thirst = 100
        self.stamina = 100
        self.temp = 50
        self.level = 1
        self.xp = 0
        self.weapon = None
        self.armor = None
        self.last_attack = 0
        self.combo = 0
        self.combo_timer = 0
        self.damage = 8
        self.cooldown = 0.4
        self.facing = 1
        self.blocking = False
        self.dodge_timer = 0
        self.dodge_cd = 0
        self.poison = 0
        self.biomes_visited = set()
        self.blocks_mined = 0
        self.blocks_placed = 0
        self.crops_harvested = 0
        self.kills = 0
        self.crafts = 0
        self.quests_done = 0
        self.bosses_killed = 0

    def effective_damage(self):
        dmg = self.damage + self.skills.bonus("combat") * 5
        if self.weapon and self.weapon in ITEMS:
            dmg += ITEMS[self.weapon].get("damage", 0)
        if self.combo >= 3:
            dmg = int(dmg * 1.5)
        return dmg

    def effective_speed(self):
        spd = 180
        if self.hunger < 30:
            spd *= 0.75
        if self.hunger < 10:
            spd *= 0.6
        spd *= 1 + self.skills.bonus("exploration") * 0.05
        return spd

    def armor_value(self):
        val = 0
        if self.armor and self.armor in ITEMS:
            val = ITEMS[self.armor].get("armor", 0)
        return val

    def update(self, dt, keys, weather_mod=1.0):
        self.combo_timer -= dt
        if self.combo_timer <= 0:
            self.combo = 0
        self.dodge_cd = max(0, self.dodge_cd - dt)
        self.dodge_timer = max(0, self.dodge_timer - dt)
        self.blocking = keys[pygame.K_q]

        spd = self.effective_speed() * dt * weather_mod
        if keys[pygame.K_LSHIFT] and self.stamina > 10 and self.hunger > 5:
            spd *= 1.5
            self.stamina -= 25 * dt
        else:
            regen = 15 + self.skills.bonus("survival") * 2
            self.stamina = min(100, self.stamina + regen * dt)

        dx = 0
        if keys[pygame.K_a]:
            dx -= spd
            self.facing = -1
        if keys[pygame.K_d]:
            dx += spd
            self.facing = 1

        if keys[pygame.K_LCTRL] and self.dodge_cd <= 0 and self.stamina > 20:
            self.dodge_timer = 0.25
            self.dodge_cd = 1.2
            self.stamina -= 20
            dx += self.facing * 120 * dt

        if keys[pygame.K_SPACE] and self.on_ground:
            self.vel.y = -14
            self.on_ground = False

        if self.dodge_timer > 0:
            dx += self.facing * 200 * dt

        self.apply_gravity()
        self.move(dx, 0, self.world)
        self.move(0, self.vel.y, self.world)
        self._fall_dmg = False
        self.env_update(dt)

        bx = min(max(int(self.rect.centerx / TILE_SIZE), 0), WORLD_WIDTH - 1)
        biome = self.world.biomes[bx]
        self.biomes_visited.add(biome)
        self._game_ref.quests.on_explore(biome)

    def env_update(self, dt):
        hunger_rate = 4 - self.skills.bonus("survival")
        thirst_rate = 5 - self.skills.bonus("survival") * 0.5
        self.hunger = max(0, self.hunger - hunger_rate * dt)
        self.thirst = max(0, self.thirst - thirst_rate * dt)
        if self.hunger == 0:
            self.health = max(0, self.health - 8 * dt)
        if self.thirst == 0:
            self.health = max(0, self.health - 12 * dt)
            self._game_ref.vision_blur = min(1.0, self._game_ref.vision_blur + dt * 0.5)
        else:
            self._game_ref.vision_blur = max(0, self._game_ref.vision_blur - dt * 0.3)

        if self.hunger < 30:
            self.stamina = max(0, self.stamina - 5 * dt)

        bx = min(max(int(self.rect.centerx / TILE_SIZE), 0), WORLD_WIDTH - 1)
        biome = self.world.biomes[bx]
        temp_map = {"desert": 0.03, "volcanic": 0.04, "snow": -0.04, "jungle": 0.01}
        self.temp += temp_map.get(biome, -0.005)
        self.temp = max(0, min(100, self.temp))

        tx = int(self.rect.centerx / TILE_SIZE)
        ty = int((self.rect.bottom - 1) / TILE_SIZE)
        tile_below = self.world.tile_at(tx, ty)
        if tile_below == TILE_LAVA:
            self.health = max(0, self.health - 18 * dt)
            self.temp = min(100, self.temp + 15 * dt)
        elif tile_below == TILE_WATER:
            self.thirst = min(100, self.thirst + 10 * dt)
        elif tile_below == TILE_CAMPFIRE:
            self.temp = max(0, self.temp - 10 * dt)

        temp_resist = self.skills.bonus("survival") * 3
        if self.temp <= 5 + temp_resist:
            self.health = max(0, self.health - 5 * dt)
        elif self.temp >= 95 - temp_resist:
            self.health = max(0, self.health - 5 * dt)

        if self.poison > 0:
            self.poison -= dt
            self.health = max(0, self.health - 6 * dt)

        w = self._game_ref.weather.weather
        if w == "rain":
            self._game_ref.vision_blur = max(self._game_ref.vision_blur, 0.05)
        if w == "sandstorm" and biome == "desert":
            self.health = max(0, self.health - 3 * dt)

    def take_damage(self, amount):
        if self.blocking:
            amount = max(1, amount // 3)
        amount = max(1, amount - self.armor_value() // 2)
        if self.dodge_timer > 0:
            return
        self.health = max(0, self.health - amount)

    def attack(self, enemies, current_time, particles):
        weapon_info = ITEMS.get(self.weapon, {})
        cd = weapon_info.get("speed", self.cooldown)
        if current_time - self.last_attack < cd:
            return
        self.last_attack = current_time
        self.stamina = max(0, self.stamina - 8)
        reach = TILE_SIZE * 2 if self.weapon == "spear" else TILE_SIZE
        hit_box = pygame.Rect(self.rect.x + self.facing * reach, self.rect.y, reach, self.rect.height)
        dmg = self.effective_damage()
        crit = weapon_info.get("crit", 0.05) + self.skills.bonus("combat") * 0.02
        if random.random() < crit:
            dmg = int(dmg * 2)
        hit_any = False
        for e in enemies:
            if hit_box.colliderect(e.rect):
                e.health = max(0, e.health - dmg)
                e.agro = True
                hit_any = True
                particles.emit(e.rect.centerx, e.rect.centery, (255, 80, 80))
        if hit_any:
            self.combo += 1
            self.combo_timer = 1.5

    def on_kill(self, enemy):
        info = ENEMY_DEFS.get(enemy.etype, {})
        self.xp += info.get("xp", 15)
        self.kills += 1
        self._game_ref.quests.on_kill(enemy.etype)
        self._game_ref.achievements.unlock("first_kill", self._game_ref)
        self.level_check()
        if random.random() < 0.3:
            drop = random.choice(["plant", "leather", "coin"])
            self.inv.add_item(drop, random.randint(1, 2))

    def tile_in_reach(self, tx, ty, reach=5):
        px = int(self.rect.centerx // TILE_SIZE)
        py = int(self.rect.centery // TILE_SIZE)
        reach += self.skills.bonus("exploration") // 2
        return abs(tx - px) <= reach and abs(ty - py) <= reach

    def gather(self, mouse_pos, camera, quests, achievements, particles):
        tx, ty = camera.screen_to_tile(mouse_pos)
        if not (0 <= tx < WORLD_WIDTH and 0 <= ty < WORLD_HEIGHT):
            return
        if not self.tile_in_reach(tx, ty) or self.stamina <= 5:
            return
        tile = self.world.tile_at(tx, ty)
        if (tx, ty) in self.world.crops and self.world.crops[(tx, ty)]["growth"] >= 100:
            crop = self.world.crops.pop((tx, ty))
            item = "wheat" if "wheat" in crop["seed"] else "corn" if "corn" in crop["seed"] else "berry"
            self.inv.add_item(item, random.randint(1, 3))
            self.world.tiles[tx][ty] = TILE_FARMLAND
            self.crops_harvested += 1
            self.stamina = max(0, self.stamina - 8)
            quests.on_harvest(item)
            return
        if tile not in SOLID_TILES:
            return
        tool = self.weapon or self.inv.hotbar_item()
        tool_info = ITEMS.get(tool, {})
        dropped = self.world.destroy_tile(tx, ty)
        if dropped:
            item = TILE_DROPS.get(dropped)
            if item:
                bonus = 1 + self.skills.bonus("farming") // 3
                self.inv.add_item(item, bonus)
                self.blocks_mined += 1
                tool_spd = tool_info.get("speed", 1.0)
                if tool_info.get("tool") == "axe" and item == "wood":
                    tool_spd = 1.4
                elif tool_info.get("tool") == "pick" and item in ("stone", "coal", "iron", "gold", "diamond"):
                    tool_spd = 1.3
                elif tool_info.get("tool") == "dig" and item in ("stone", "plant"):
                    tool_spd = 1.2
                mine_bonus = 1 + self.skills.bonus("crafting") * 0.05
                self.stamina = max(0, self.stamina - 12 / (tool_spd * mine_bonus))
                self.xp += 2
                quests.on_gather(item)
                particles.emit(tx * TILE_SIZE + 16, ty * TILE_SIZE + 16, TILE_COLORS.get(dropped, (150, 150, 150)))

    def place_block(self, mouse_pos, camera):
        tx, ty = camera.screen_to_tile(mouse_pos)
        if not (0 <= tx < WORLD_WIDTH and 0 <= ty < WORLD_HEIGHT):
            return
        if not self.tile_in_reach(tx, ty):
            return
        block_rect = pygame.Rect(tx * TILE_SIZE, ty * TILE_SIZE, TILE_SIZE, TILE_SIZE)
        if block_rect.colliderect(self.rect):
            return
        item = self.inv.hotbar_item() or "wood"
        info = ITEMS.get(item, {})
        tile = info.get("place", TILE_WOOD)
        if item == "wood":
            tile = TILE_WOOD
        if not self.inv.remove_item(item, 1):
            return
        if self.world.place_tile(tx, ty, tile):
            self.blocks_placed += 1
        else:
            self.inv.add_item(item, 1)

    def plant_seed(self, mouse_pos, camera):
        tx, ty = camera.screen_to_tile(mouse_pos)
        if not self.tile_in_reach(tx, ty):
            return
        seed = self.inv.hotbar_item()
        if not seed or not seed.startswith("seed_"):
            return
        if self.inv.remove_item(seed, 1):
            if not self.world.plant_crop(tx, ty, seed):
                self.inv.add_item(seed, 1)

    def craft(self, recipe_key, quests, achievements):
        recipe = CRAFTING.get(recipe_key)
        if not recipe:
            return False
        items = list(recipe_key)
        for i in range(0, len(items), 2):
            if self.inv.count(items[i]) < items[i + 1]:
                return False
        for i in range(0, len(items), 2):
            self.inv.remove_item(items[i], items[i + 1])
        out_item, out_count = recipe
        bonus = 1 + (1 if self.skills.bonus("crafting") >= 2 else 0)
        self.inv.add_item(out_item, out_count * bonus)
        if ITEMS.get(out_item, {}).get("weapon"):
            self.weapon = out_item
        if ITEMS.get(out_item, {}).get("armor"):
            self.armor = out_item
        self.crafts += 1
        self.xp += 10
        quests.on_craft(out_item)
        achievements.unlock("first_craft", self._game_ref)
        achievements.unlock(f"craft_{min(self.crafts, 25)}", self._game_ref)
        if out_item in ("sword", "bow", "spear", "staff"):
            achievements.unlock(f"wield_{out_item}", self._game_ref)
        self.level_check()
        return True

    def consume(self, item_id):
        if self.inv.remove_item(item_id, 1):
            info = ITEMS.get(item_id, {})
            self.health = min(self.max_health, self.health + info.get("health", 0))
            self.hunger = min(100, self.hunger + info.get("hunger", 0))
            self.thirst = min(100, self.thirst + info.get("thirst", 0))

    def level_check(self):
        while self.xp >= self.level * 50:
            self.xp -= self.level * 50
            self.level += 1
            self.max_health += 5 + self.skills.bonus("survival") * 4
            self.stamina = min(100, self.stamina + 10)
            self.damage += 1 + self.skills.bonus("combat")
            self.health = self.max_health
            self.skills.add_point()

    def draw(self, surf, cam):
        color = self.color
        if self.dodge_timer > 0:
            color = (255, 255, 150)
        elif self.blocking:
            color = (150, 150, 200)
        pygame.draw.rect(surf, color, cam.apply(self.rect))
        if self.weapon:
            wx = self.rect.right if self.facing > 0 else self.rect.left - 8
            pygame.draw.rect(surf, (180, 180, 180),
                             cam.apply(pygame.Rect(wx, self.rect.centery - 4, 8, 8)))


class Enemy(Actor):
    def __init__(self, x, y, etype, world):
        info = ENEMY_DEFS.get(etype, {"hp": 30, "spd": 70, "dmg": 5, "color": (190, 50, 50), "disp": "hostile", "xp": 10})
        super().__init__(x, y, TILE_SIZE - 8, TILE_SIZE - 8, info["color"])
        self.world = world
        self.etype = etype
        self.health = info["hp"]
        self.max_hp = info["hp"]
        self.speed = info["spd"]
        self.damage = info["dmg"]
        self.disposition = info["disp"]
        self.xp = info["xp"]
        self.dir = random.choice([-1, 1])
        self.last_hit = 0
        self.agro = self.disposition == "hostile"

    def update(self, dt, player, is_night):
        if self.health <= 0:
            return
        if self.disposition == "passive":
            if abs(self.rect.centerx - player.rect.centerx) < TILE_SIZE * 4:
                self.dir = -1 if player.rect.centerx > self.rect.centerx else 1
                self.vel.x = self.dir * self.speed * dt * 1.2
            else:
                self.vel.x = self.dir * self.speed * dt * 0.2
        elif self.disposition == "neutral":
            if self.agro or abs(self.rect.centerx - player.rect.centerx) < TILE_SIZE * 3:
                self.agro = True
                self.dir = 1 if player.rect.centerx > self.rect.centerx else -1
                self.vel.x = self.dir * self.speed * dt
            else:
                self.vel.x = self.dir * self.speed * dt * 0.3
        else:
            detect = TILE_SIZE * (10 if is_night else 8)
            if abs(self.rect.centerx - player.rect.centerx) < detect:
                self.dir = 1 if player.rect.centerx > self.rect.centerx else -1
                mult = 1.2 if self.disposition == "elite" else 1.0
                self.vel.x = self.dir * self.speed * dt * mult
            else:
                self.vel.x = self.dir * self.speed * dt * 0.3

        self.apply_gravity()
        self.move(self.vel.x, 0, self.world)
        self.move(0, self.vel.y, self.world)

        if self.damage > 0 and self.rect.colliderect(player.rect) and time.time() - self.last_hit > 0.8:
            if self.disposition != "passive" and (self.agro or self.disposition in ("hostile", "elite")):
                player.take_damage(self.damage)
                self.last_hit = time.time()

    def draw(self, surf, cam):
        r = cam.apply(self.rect)
        pygame.draw.rect(surf, self.color, r)
        if self.disposition == "elite":
            pygame.draw.rect(surf, (255, 200, 50), r, 2)


class Boss(Enemy):
    def __init__(self, x, y, boss_def, world):
        super().__init__(x, y, "boss", world)
        self.name = boss_def["name"]
        self.health = boss_def["hp"]
        self.max_hp = boss_def["hp"]
        self.damage = boss_def["dmg"]
        self.loot = boss_def["loot"]
        self.disposition = "elite"
        self.color = (220, 80, 80)
        self.phase = 1
        self.timer = 0
        self.rect = pygame.Rect(x, y, TILE_SIZE * 2, TILE_SIZE * 2)

    def update(self, dt, player, is_night):
        if self.health < self.max_hp * 0.6:
            self.phase = 2
        if self.health < self.max_hp * 0.3:
            self.phase = 3
        self.timer += dt
        if self.timer > 2.0 / self.phase:
            self.timer = 0
            self.dir *= -1
            if self.phase >= 2 and random.random() < 0.4:
                player.take_damage(5 + self.phase * 2)
        self.speed = 90 + self.phase * 10
        super().update(dt, player, is_night)

    def draw(self, surf, cam):
        r = cam.apply(self.rect)
        pygame.draw.rect(surf, self.color, r)
        pygame.draw.rect(surf, (255, 220, 100), r, 3)
        bar_w = r.w
        pct = self.health / self.max_hp
        pygame.draw.rect(surf, (60, 0, 0), (r.x, r.y - 8, bar_w, 5))
        pygame.draw.rect(surf, (220, 50, 50), (r.x, r.y - 8, int(bar_w * pct), 5))


class Villager:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x * TILE_SIZE, y * TILE_SIZE - TILE_SIZE, TILE_SIZE - 4, TILE_SIZE * 2 - 4)
        self.trade_idx = 0

    def draw(self, surf, cam):
        pygame.draw.rect(surf, (200, 160, 120), cam.apply(self.rect))
        pygame.draw.rect(surf, (80, 50, 30), cam.apply(pygame.Rect(self.rect.x + 4, self.rect.y, 8, 8)))


# ---------------------------------------------------------------------------
# Main game
# ---------------------------------------------------------------------------

class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Ultimate 2D Survival")
        self.clock = pygame.time.Clock()
        self.world = World()
        self.player = Player(self.world, self)
        self.camera = Camera(SCREEN_WIDTH, SCREEN_HEIGHT)
        self.enemies = self.spawn_enemies(day=True)
        self.bosses = []
        self.villagers = [Villager(x, y) for x, y in self.world.villages[:6]]
        self.day_time = 0.0
        self.days_survived = 0
        self.weather = WeatherManager()
        self.quests = QuestManager()
        self.achievements = AchievementManager()
        self.particles = ParticleSystem()
        self.running = True
        self.game_over = False
        self.message = ""
        self.message_timer = 0
        self.vision_blur = 0
        self.show_craft = False
        self.show_skills = False
        self.font = pygame.font.SysFont("Arial", 16)
        self.font_lg = pygame.font.SysFont("Arial", 22, bold=True)
        self.font_sm = pygame.font.SysFont("Arial", 13)
        self.water_anim = 0.0
        self.hard_mode = False
        self.quests.offer(random.choice(QUEST_TEMPLATES))

    @property
    def is_night(self):
        return self.day_time >= DAY_LENGTH * 0.5

    def spawn_enemies(self, day=True):
        enemies = []
        for _ in range(14 if day else 8):
            bx = random.randint(20, WORLD_WIDTH - 20)
            if self.world.biomes[bx] in ("ocean", "volcanic"):
                bx, _ = self.world.safe_spawn_x(bx)
            sy = self.world.surface_at(bx)
            biome = self.world.biomes[bx]
            pool = BIOME_DEFS[biome]["enemies"]
            if day:
                pool = [e for e in pool if ENEMY_DEFS.get(e, {}).get("disp") in ("passive", "neutral")] or pool[:1]
            else:
                pool = [e for e in pool if ENEMY_DEFS.get(e, {}).get("disp") in ("hostile", "neutral", "elite")] or pool
            if not pool:
                continue
            etype = random.choice(pool)
            enemies.append(Enemy(bx * TILE_SIZE, sy * TILE_SIZE - TILE_SIZE, etype, self.world))
        if not day and random.random() < 0.5:
            bx, sy = self.world.safe_spawn_x(int(self.player.rect.centerx // TILE_SIZE))
            enemies.append(Enemy(bx * TILE_SIZE, sy * TILE_SIZE - TILE_SIZE, "zombie", self.world))
        return enemies

    def spawn_boss(self):
        bx, sy = self.world.safe_spawn_x(int(self.player.rect.centerx // TILE_SIZE))
        boss_def = random.choice(BOSSES)
        self.bosses.append(Boss(bx * TILE_SIZE, sy * TILE_SIZE - TILE_SIZE * 2, boss_def, self.world))
        self.message = f"Boss appeared: {boss_def['name']}!"
        self.message_timer = 4

    def spawn_elite(self):
        bx, sy = self.world.safe_spawn_x(random.randint(0, WORLD_WIDTH - 1))
        etype = random.choice(["giant_spider", "dark_knight", "cave_beast"])
        self.enemies.append(Enemy(bx * TILE_SIZE, sy * TILE_SIZE - TILE_SIZE, etype, self.world))

    def handle_events(self):
        craft_map = {
            pygame.K_c: "workbench", pygame.K_v: "axe", pygame.K_g: "pickaxe",
            pygame.K_h: "shovel", pygame.K_f: "food", pygame.K_y: "torch",
            pygame.K_u: "campfire", pygame.K_x: "sword", pygame.K_z: "bow",
            pygame.K_p: "planks",
        }
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.MOUSEBUTTONDOWN and not self.game_over:
                pos = pygame.mouse.get_pos()
                if event.button == 1:
                    self.player.attack(self.enemies + self.bosses, time.time(), self.particles)
                elif event.button == 3:
                    if pygame.key.get_mods() & pygame.KMOD_SHIFT:
                        self.player.plant_seed(pos, self.camera)
                    else:
                        self.player.gather(pos, self.camera, self.quests, self.achievements, self.particles)
                elif event.button == 2:
                    self.player.place_block(pos, self.camera)
            elif event.type == pygame.KEYDOWN:
                if self.game_over:
                    if event.key == pygame.K_r:
                        self.__init__()
                    elif event.key == pygame.K_ESCAPE:
                        self.running = False
                    continue
                p = self.player
                if event.key == pygame.K_TAB:
                    self.show_craft = not self.show_craft
                elif event.key == pygame.K_k:
                    self.show_skills = not self.show_skills
                elif event.key == pygame.K_j:
                    if not self.quests.active:
                        opts = [q for q in QUEST_TEMPLATES if q["id"] not in self.quests.completed]
                        if opts:
                            self.quests.offer(random.choice(opts))
                            self.message = f"New quest: {self.quests.active['desc']}"
                            self.message_timer = 3
                elif event.key == pygame.K_e:
                    p.place_block(pygame.mouse.get_pos(), self.camera)
                elif event.key == pygame.K_b:
                    p.consume(p.inv.hotbar_item() or "food")
                elif event.key in (pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4, pygame.K_5,
                                   pygame.K_6, pygame.K_7, pygame.K_8, pygame.K_9):
                    p.inv.hotbar = event.key - pygame.K_1
                elif event.key == pygame.K_t:
                    for v in self.villagers:
                        if abs(v.rect.centerx - p.rect.centerx) < TILE_SIZE * 4:
                            offer = TRADE_OFFERS[v.trade_idx % len(TRADE_OFFERS)]
                            v.trade_idx += 1
                            kind, a, n, b, m = offer
                            if kind == "buy" and p.inv.count(b) >= m:
                                p.inv.remove_item(b, m)
                                p.inv.add_item(a, n)
                                self.message = f"Bought {n} {a}"
                            elif kind == "sell" and p.inv.count(a) >= n:
                                p.inv.remove_item(a, n)
                                p.inv.add_item(b, m)
                                self.message = f"Sold for {m} coins"
                            self.message_timer = 2
                            break
                elif event.key in craft_map:
                    key = CRAFT_KEYS.get(craft_map[event.key])
                    if key and p.craft(key, self.quests, self.achievements):
                        self.message = f"Crafted {craft_map[event.key]}"
                        self.message_timer = 2
                elif event.key == pygame.K_n and p.inv.count("water") >= 1:
                    p.craft(("water", 1), self.quests, self.achievements)
                if self.show_skills and event.key in (pygame.K_UP, pygame.K_DOWN):
                    trees = list(SKILL_TREES.keys())
                    idx = trees.index(getattr(self, "_skill_sel", trees[0]))
                    if event.key == pygame.K_UP:
                        idx = (idx - 1) % len(trees)
                    else:
                        idx = (idx + 1) % len(trees)
                    self._skill_sel = trees[idx]
                if self.show_skills and event.key == pygame.K_RETURN:
                    tree = getattr(self, "_skill_sel", "combat")
                    if p.skills.upgrade(tree):
                        self.message = f"Upgraded {tree} skill!"
                        self.message_timer = 2

    def update(self, dt):
        keys = pygame.key.get_pressed()
        bx = min(max(int(self.player.rect.centerx / TILE_SIZE), 0), WORLD_WIDTH - 1)
        biome = self.world.biomes[bx]
        prev_day = int(self.day_time // DAY_LENGTH)
        self.day_time += dt
        cur_day = int(self.day_time // DAY_LENGTH)
        if cur_day > prev_day:
            self.days_survived += 1

        self.weather.update(dt, biome)
        self.world.update_crops(dt, self.weather.weather)
        self.player.update(dt, keys, self.weather.movement_mod())

        for e in list(self.enemies):
            e.update(dt, self.player, self.is_night)
            if e.health <= 0:
                self.enemies.remove(e)
                self.player.on_kill(e)

        for boss in list(self.bosses):
            boss.update(dt, self.player, self.is_night)
            if boss.health <= 0:
                loot_item, loot_n = boss.loot
                self.player.inv.add_item(loot_item, loot_n)
                self.player.inv.add_item("coin", 50)
                self.player.xp += 150
                self.player.bosses_killed += 1
                self.player.level_check()
                self.bosses.remove(boss)
                self.quests.on_boss()
                self.achievements.unlock("first_boss", self)
                self.achievements.unlock(f"boss_{min(self.player.bosses_killed, 10)}", self)
                if boss.name == "World Destroyer":
                    self.hard_mode = True
                    self.achievements.unlock("hard_mode", self)
                self.message = f"Defeated {boss.name}!"
                self.message_timer = 4
                self.particles.emit(boss.rect.centerx, boss.rect.centery, (255, 200, 50), 20, 80)

        max_enemies = 16 if self.is_night else 10
        if len(self.enemies) < max_enemies and random.random() < (0.04 if self.is_night else 0.015):
            bx = random.randint(10, WORLD_WIDTH - 10)
            if self.world.biomes[bx] in ("ocean", "volcanic"):
                bx, _ = self.world.safe_spawn_x(bx)
            sy = self.world.surface_at(bx)
            biome = self.world.biomes[bx]
            pool = BIOME_DEFS[biome]["enemies"]
            if self.is_night:
                pool = [e for e in pool if ENEMY_DEFS.get(e, {}).get("disp") != "passive"] or pool
            etype = random.choice(pool)
            self.enemies.append(Enemy(bx * TILE_SIZE, sy * TILE_SIZE - TILE_SIZE, etype, self.world))

        if self.is_night and random.random() < 0.003:
            self.spawn_elite()

        if self.player.level >= 5 and not self.bosses and random.random() < 0.008:
            self.spawn_boss()

        if self.quests.is_done():
            msg = self.quests.complete(self.player, self.achievements)
            if msg:
                self.message = msg
                self.message_timer = 3
                if not self.quests.active:
                    opts = [q for q in QUEST_TEMPLATES if q["id"] not in self.quests.completed]
                    if opts:
                        self.quests.offer(random.choice(opts))

        if self.player.health <= 0 or self.player.rect.top > WORLD_HEIGHT * TILE_SIZE:
            self.game_over = True

        self.achievements.check(self)
        self.achievements.update(dt)
        self.particles.update(dt)
        self.message_timer = max(0, self.message_timer - dt)
        self.water_anim += dt
        self.camera.update(self.player.rect)

    def sky_color(self):
        t = (self.day_time % DAY_LENGTH) / DAY_LENGTH
        if t < 0.5:
            p = t / 0.5
            return (int(40 + 60 * p), int(60 + 100 * p), int(120 + 80 * p))
        p = (t - 0.5) / 0.5
        return (int(100 - 80 * p), int(160 - 130 * p), int(200 - 140 * p))

    def draw_lighting(self, left, right, top, bottom):
        if not self.is_night and self.weather.visibility(False) > 0.85:
            return
        dark = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        alpha = 160 if self.is_night else 60
        dark.fill((0, 0, 20, alpha))
        sources = self.world.light_sources(left, right, top, bottom)
        sources.append((self.player.rect.centerx, self.player.rect.centery, 70))
        for sx, sy, radius in sources:
            cx = int(sx - self.camera.x)
            cy = int(sy - self.camera.y)
            for r in range(radius, 0, -15):
                a = int(80 * (1 - r / radius))
                pygame.draw.circle(dark, (0, 0, 20, max(0, alpha - a)), (cx, cy), r)
        self.screen.blit(dark, (0, 0), special_flags=pygame.BLEND_RGBA_SUB)

    def draw_weather(self):
        w = self.weather.weather
        if w == "clear":
            return
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        if w == "rain" or w == "storm":
            for _ in range(int(80 * self.weather.intensity)):
                x = random.randint(0, SCREEN_WIDTH)
                y = random.randint(0, SCREEN_HEIGHT)
                pygame.draw.line(overlay, (100, 140, 200, 120), (x, y), (x - 3, y + 12), 1)
        elif w == "snow":
            for _ in range(int(50 * self.weather.intensity)):
                x = random.randint(0, SCREEN_WIDTH)
                y = random.randint(0, SCREEN_HEIGHT)
                pygame.draw.circle(overlay, (240, 240, 255, 180), (x, y), 2)
        elif w == "fog":
            overlay.fill((180, 180, 190, int(80 * self.weather.intensity)))
        elif w == "sandstorm":
            overlay.fill((200, 170, 100, int(70 * self.weather.intensity)))
        self.screen.blit(overlay, (0, 0))

    def draw(self):
        self.screen.fill(self.sky_color())
        left = int(self.camera.x // TILE_SIZE)
        right = min(WORLD_WIDTH, left + SCREEN_WIDTH // TILE_SIZE + 2)
        top = int(self.camera.y // TILE_SIZE)
        bottom = min(WORLD_HEIGHT, top + SCREEN_HEIGHT // TILE_SIZE + 2)

        for x in range(left, right):
            for y in range(top, bottom):
                tile = self.world.tiles[x][y]
                color = TILE_COLORS.get(tile, TILE_COLORS[TILE_EMPTY])
                if tile == TILE_WATER:
                    wave = int(math.sin(self.water_anim * 3 + x * 0.3) * 8)
                    color = (color[0] + wave, color[1] + wave // 2, color[2])
                rect = pygame.Rect(x * TILE_SIZE, y * TILE_SIZE, TILE_SIZE, TILE_SIZE)
                pygame.draw.rect(self.screen, color, self.camera.apply(rect))
                if tile == TILE_WHEAT:
                    pygame.draw.line(self.screen, (180, 170, 40),
                                     (rect.x - self.camera.x + 8, rect.y - self.camera.y + 24),
                                     (rect.x - self.camera.x + 24, rect.y - self.camera.y + 8), 2)

        for v in self.villagers:
            v.draw(self.screen, self.camera)
        self.player.draw(self.screen, self.camera)
        for e in self.enemies + self.bosses:
            e.draw(self.screen, self.camera)
        self.particles.draw(self.screen, self.camera)
        self.draw_lighting(left, right, top, bottom)
        self.draw_weather()
        self.draw_ui()

        vis = self.weather.visibility(self.is_night)
        if vis < 1.0 or self.vision_blur > 0:
            fog = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            a = int((1 - vis) * 180 + self.vision_blur * 60)
            fog.fill((0, 0, 0, min(200, a)))
            self.screen.blit(fog, (0, 0))

        if self.game_over:
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 200))
            self.screen.blit(overlay, (0, 0))
            t1 = self.font_lg.render("GAME OVER", True, (255, 100, 100))
            t2 = self.font.render(f"Level {self.player.level}  Days {self.days_survived}  Kills {self.player.kills}", True, (200, 200, 200))
            t3 = self.font.render(f"Achievements: {len(self.achievements.unlocked)}/{len(ACHIEVEMENTS)}  Press R to restart", True, (180, 180, 180))
            self.screen.blit(t1, ((SCREEN_WIDTH - t1.get_width()) // 2, SCREEN_HEIGHT // 2 - 40))
            self.screen.blit(t2, ((SCREEN_WIDTH - t2.get_width()) // 2, SCREEN_HEIGHT // 2))
            self.screen.blit(t3, ((SCREEN_WIDTH - t3.get_width()) // 2, SCREEN_HEIGHT // 2 + 30))

        pygame.display.flip()

    def draw_ui(self):
        ui_y = SCREEN_HEIGHT - 120
        pygame.draw.rect(self.screen, (15, 15, 20), (0, ui_y, SCREEN_WIDTH, 120))

        bars = [
            (self.player.health / self.player.max_health, (200, 50, 50), "HP"),
            (self.player.hunger / 100, (220, 140, 30), "H"),
            (self.player.thirst / 100, (50, 150, 220), "T"),
            (self.player.stamina / 100, (100, 200, 100), "S"),
            (self.player.temp / 100, (200, 100, 200), "°"),
        ]
        for i, (pct, col, _) in enumerate(bars):
            y = ui_y + 8 + i * 18
            pygame.draw.rect(self.screen, (60, 60, 60), (10, y, 180, 12))
            pygame.draw.rect(self.screen, col, (10, y, int(180 * pct), 12))

        phase = "Night" if self.is_night else "Day"
        info = (f"Lv{self.player.level}  {phase}  {self.weather.weather.title()}  "
                f"Coins:{self.player.inv.count('coin')}  XP:{self.player.xp}")
        self.screen.blit(self.font.render(info, True, (200, 200, 200)), (200, ui_y + 8))

        for i in range(9):
            x = 200 + i * 42
            y = ui_y + 32
            sel = i == self.player.inv.hotbar
            pygame.draw.rect(self.screen, (80, 80, 90) if sel else (50, 50, 55), (x, y, 38, 38), 2 if sel else 1)
            slot = self.player.inv.slots[i]
            if slot:
                name = slot[0][:4]
                self.screen.blit(self.font_sm.render(name, True, (220, 220, 220)), (x + 2, y + 4))
                self.screen.blit(self.font_sm.render(str(slot[1]), True, (180, 180, 180)), (x + 2, y + 22))

        if self.player.weapon:
            self.screen.blit(self.font_sm.render(f"Wpn:{self.player.weapon}", True, (180, 200, 180)), (200, ui_y + 76))
        if self.player.armor:
            self.screen.blit(self.font_sm.render(f"Armor:{self.player.armor}", True, (180, 200, 180)), (320, ui_y + 76))

        if self.quests.active:
            q = self.quests.active
            prog = self.quests.progress
            if q["type"] == "gather":
                status = f"{prog['gathered']}/{q['count']}"
            elif q["type"] == "kill":
                status = f"{prog['killed']}/{q['count']}"
            elif q["type"] == "craft":
                status = f"{prog['crafted']}/{q['count']}"
            elif q["type"] == "explore":
                status = "Done!" if prog.get("explored") else "..."
            else:
                status = str(prog.get("bosses", 0))
            self.screen.blit(self.font_sm.render(f"Quest: {q['desc']} [{status}]", True, (255, 220, 100)), (200, ui_y + 96))

        if self.message_timer > 0:
            t = self.font.render(self.message, True, (255, 255, 150))
            self.screen.blit(t, ((SCREEN_WIDTH - t.get_width()) // 2, 60))

        if self.achievements.popup and self.achievements.popup_timer > 0:
            t = self.font.render(self.achievements.popup, True, (255, 215, 0))
            self.screen.blit(t, ((SCREEN_WIDTH - t.get_width()) // 2, 90))

        if self.show_craft:
            self.draw_craft_menu()
        if self.show_skills:
            self.draw_skill_menu()

        help_txt = ("A/D move  Space jump  Shift sprint  Ctrl dodge  Q block  LMB attack  "
                    "RMB mine  Shift+RMB plant  E place  Tab craft  K skills  J quest  T trade")
        self.screen.blit(self.font_sm.render(help_txt, True, (120, 120, 130)), (10, ui_y + 104))

    def draw_craft_menu(self):
        panel = pygame.Surface((420, 340), pygame.SRCALPHA)
        panel.fill((20, 20, 30, 230))
        px, py = SCREEN_WIDTH // 2 - 210, SCREEN_HEIGHT // 2 - 170
        self.screen.blit(panel, (px, py))
        self.screen.blit(self.font_lg.render("Crafting", True, (255, 255, 255)), (px + 10, py + 8))
        y = py + 40
        shortcuts = [
            ("C", "workbench"), ("V", "axe"), ("G", "pickaxe"), ("H", "shovel"),
            ("Y", "torch"), ("U", "campfire"), ("X", "sword"), ("Z", "bow"),
            ("F", "food"), ("P", "planks"), ("Rod", "fishing_rod"),
        ]
        for key, name in shortcuts:
            self.screen.blit(self.font_sm.render(f"[{key}] {name}", True, (200, 200, 200)), (px + 10, y))
            y += 18
            if y > py + 310:
                break

    def draw_skill_menu(self):
        panel = pygame.Surface((360, 280), pygame.SRCALPHA)
        panel.fill((20, 20, 30, 230))
        px, py = SCREEN_WIDTH // 2 - 180, SCREEN_HEIGHT // 2 - 140
        self.screen.blit(panel, (px, py))
        p = self.player
        self.screen.blit(self.font_lg.render(f"Skills ({p.skills.points} pts)", True, (255, 255, 255)), (px + 10, py + 8))
        y = py + 40
        for tree, perks in SKILL_TREES.items():
            lvl = p.skills.levels[tree]
            perk = perks[lvl] if lvl < len(perks) else "MAX"
            sel = getattr(self, "_skill_sel", "combat") == tree
            col = (255, 255, 150) if sel else (180, 180, 180)
            self.screen.blit(self.font.render(f"{tree.title()} Lv{lvl}: {perk}", True, col), (px + 10, y))
            y += 28
        self.screen.blit(self.font_sm.render("Up/Down select  Enter upgrade", True, (140, 140, 150)), (px + 10, py + 250))

    def run(self):
        while self.running:
            dt = self.clock.tick(60) / 1000.0
            self.handle_events()
            if not self.game_over:
                self.update(dt)
            self.draw()
        pygame.quit()


if __name__ == "__main__":
    Game().run()
