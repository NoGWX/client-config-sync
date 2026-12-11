# SIG:8515eacf6b2fa5b77b939276b6c0478c76c480ff7e968206b58ef13f7331a036
import os
import psutil
import pymem
from win32api import GetFileVersionInfo, HIWORD, LOWORD
from pattern_scanner import GW2PatternScanner

# ==============================================================================
# 1. Base Pointers & Code Patch Offsets (Fallback values; auto-resolved at start)
# ==============================================================================
xxxx1  = 0x0268F838  # base_core_address
xxxx2  = 0x12874D8   # skyscalegreenbaraddress
xxxx3  = 0x14364BB   # griffoninstaboostaddress
xxxx4  = 0x12344A6   # fishingmasteraddress
xxxx5  = 0x14364C4   # skiffmasteraddress
xxxx6  = 0x15C5AB9   # clippingaddress
xxxx7  = 0x15C5ABD   # fullclippingaddress
xxxx8  = 0x2564730   # map_addr
xxxx9  = 0x028C5E5C  # interacting
xxxx10 = 30000       # interacting_value
xxxx11 = 0x028D3240  # mountzom
xxxx12 = 0x026892D0  # playerzom
xxxx13 = 0xA6A0BC    # fgaddr (No Fog)
xxxx14 = 0xA6A0B3    # fg2addr (Clear Surface)
xxxx15 = 0x39D14E    # jeneng (ESP Nametags)
xxxx16 = 0x3B0A28    # padang (ESP Brightness)
xxxx17 = 0x3ADA87    # viewdist (ESP View Distance)
xxxx18 = 0x3AFB65    # darah1 (ESP HP/Level 1)
xxxx19 = 0x151EFA6   # darah2 (ESP HP/Level 2)
xxxx20 = 0x970BC2    # mprdr (Map Radar)
xxxx21 = 0x3B12D7    # objjeneng (Object ESP Name)
xxxx22 = 0x3B14CA    # objdarah (Object ESP HP)
xxxx23 = 0x97094D    # anglersense (Fishing Angler Sense)
xxxx24 = 0x0         # proskiff (unused)
xxxx25 = 0x028B0D98  # life_base_addr

# ==============================================================================
# 2. Structure & Pointer-Chain Offsets (Remote-updatable for GW2X.py)
# ==============================================================================
# Coordinates & Movement (xxxx30-xxxx35 are auto-shifted at runtime if needed)
xxxx26 = [152, 80, 320, 280]  # ground_offset_mem
xxxx27 = [152, 80, 320, 288]  # xpos_offset_mem
xxxx28 = [152, 80, 320, 292]  # zpos_offset_mem
xxxx29 = [152, 80, 320, 296]  # ypos_offset_mem
xxxx30 = [120, 32, 80, 724]   # grafity_offset_mem (Fly Up)
xxxx31 = [152, 56, 80, 732]   # wallclimb_offset_mem (Wall Climb)
xxxx32 = [152, 56, 80, 760]   # speed_offset_mem
xxxx33 = [152, 56, 80, 756]   # speed_offset_mem1
xxxx34 = [152, 56, 80, 752]   # speed_offset_mem2
xxxx35 = [152, 56, 80, 796]   # downrate_glider_offset_mem (Pro Glider)

# Mounts & Health
xxxx36 = [152, 16, 912, 12]   # mountstamina_offset_mem
xxxx37 = [152, 16, 912, 20]   # mounttype_offset_mem
xxxx38 = [180]                # player_health_offset_mem
xxxx39 = [184]                # player_maxhealth_offset_mem

# Fishing
xxxx40 = [1368, 96, 24, 128]  # fishing_offset_mem
xxxx41 = [1368, 96, 24, 132]  # fishing_fish_bar_offset_mem
xxxx42 = [1368, 96, 24, 136]  # fishing_player_bar_offset_mem
xxxx43 = [1368, 96, 24, 104]  # fishing_insta_hook_offset_mem
xxxx44 = [1368, 96, 24, 368]  # fishing_active_offset_mem
xxxx45 = [1368, 0, 204]       # fishing_power_offset_mem
xxxx46 = [1368, 0, 100]       # fishing_power_offset_mem1
xxxx47 = [1368, 0, 396]       # fishing_power_offset_mem2
xxxx48 = [1368, 0, 544]       # fishing_power_offset_mem3

# Camera (Zoom & FOV)
xxxx49 = [132]                # mountzoom_offset_mem
xxxx50 = [144]                # mountzoom_offset_mem2
xxxx51 = [148]                # mountzoom_offset_mem3
xxxx52 = [120]                # mountzoom_offset_mem4 / _min
xxxx53 = [60]                 # playerzoom_offset_mem
xxxx54 = [56]                 # playerzoom_offset_mem_min
xxxx55 = [36]                 # playerfov_offset_mem
xxxx56 = [32]                 # playerfov_offset_mem2 / _min

# ==============================================================================
# 3. Patch Values & Core Configuration
# ==============================================================================
zzzz1  = 8493291127782557243
zzzz2  = 8493291127782555705
zzzz3  = 2958583480223892495  # 0F 84 15 01 00 00 0F 29
zzzz4  = 2958742426706710672  # 90 90 90 90 90 90 0F 29
zzzz5  = 6368300004646274291
zzzz6  = 6368304402692785395
zzzz7  = 1517730614438924275
zzzz8  = 1517730614455701491
zzzz9  = 1140
zzzz10 = 1259
zzzz11 = 43892
zzzz12 = 43893
zzzz13 = 9588
zzzz14 = 9707
zzzz15 = 33807
zzzz16 = 34063
zzzz17 = 1149297670445142003
zzzz18 = 1149297670310924275
zzzz19 = 1157411189148619023
zzzz20 = 1157411189149143311
zzzz21 = 690491201
zzzz22 = 2425393296
zzzz23 = 14783082477558173505
zzzz24 = 14783082890418753680
zzzz25 = 13990448822393769971
zzzz26 = 13990448839573639155
zzzz27 = 1157411069511667699
zzzz28 = 1157410828993499123
zzzz29 = 8417936958505357299
zzzz30 = 8417936924145618931
zzzz31 = 30581
zzzz32 = 30580
zzzz33 = 4083
zzzz34 = 37008
zzzz35 = 0xA8
zzzz36 = 789519733
zzzz37 = 789519732
zzzz38 = 0x105
zzzz39 = 997507205
zzzz40 = 997572741

core_update = "AUTO-AOB"
messagex = "Version mismatch"
LWS4_EOD_AND_SOTO_MAP_LIST = []
pvp_pve_map = []


def _detect_gw2_version(fallback: str = "1.0.0.1") -> str:
    for proc in psutil.process_iter(["name", "exe"]):
        if proc.info["name"] == "Gw2-64.exe" and proc.info["exe"]:
            info = GetFileVersionInfo(os.path.abspath(proc.info["exe"]), "\\")
            ms, ls = info["FileVersionMS"], info["FileVersionLS"]
            return f"{HIWORD(ms)}.{LOWORD(ms)}.{HIWORD(ls)}.{LOWORD(ls)}"
    return fallback


versionnow = _detect_gw2_version()

# ==============================================================================
# 4. Diagnostic Knowledge Base (Used in Admin Reports Only)
# ==============================================================================
OFFSET_METADATA = {
    "xxxx1": {
        "features": "Player coordinates, Teleport, Fly/NoClip movement, Speedhack, Map Teleport",
        "search": (
            "1) Search player X coordinate (Float) in Cheat Engine -> 'Find out what accesses this address'.\n"
            "   2) Pointer scan the base address down to a green static address in Gw2-64.exe.\n"
            "   3) Alternatively, search disassembler for '48 8D 0D ?? ?? ?? ?? 48 8D 05 ?? ?? ?? ?? 48 89 05' (+0x38 to target)."
        ),
    },
    "xxxx2": {
        "features": "CRITICAL STARTUP CHECK (blocks GW2X launch!) + Skyscale infinite energy",
        "search": (
            "1) AoB scan in Cheat Engine for: 'F3 0F 11 49 04 C3 F3 0F 11 59 04 C3' (usually yields 2 hits).\n"
            "   2) Pick the hit close to the old offset (original bytes 'F3 0F', patched '90 90').\n"
            "   3) Or search Skyscale stamina bar (Float) -> 'Find out what writes' -> 'movss [rcx+04], xmm1' (F3 0F 11 49 04)."
        ),
    },
    "xxxx3": {
        "features": "Griffon Insta-Boost & Roller Beetle Boost",
        "search": (
            "1) AoB scan for original bytes: 'F3 0F 58 49 08 85 D2 74' (addss xmm1, [rcx+08]; test edx, edx; je ...).\n"
            "   2) Always located exactly 9 bytes BEFORE Skiff Max Speed (xxxx5) in the same function."
        ),
    },
    "xxxx4": {
        "features": "Pro Fishing (Instant Catch / Fishing Minigame)",
        "search": (
            "1) AoB scan for original bytes: 'F3 0F 10 53 18 0F 28 C2' (movss xmm2, [rbx+18]; movaps xmm0, xmm2).\n"
            "   2) If not found: search 'F3 0F 10 53 18' and look for 'movaps xmm0, xmm2' right after."
        ),
    },
    "xxxx5": {
        "features": "Skiff Max Speed",
        "search": (
            "1) AoB scan for original bytes: 'F3 0F 59 49 3C F3 0F 10' (mulss xmm1, [rcx+3C]).\n"
            "   2) Always located exactly 9 bytes AFTER Griffon/Beetle Boost (xxxx3)."
        ),
    },
    "xxxx6": {
        "features": "Clipping (Walk through walls/objects)",
        "search": (
            "1) AoB scan for combined block: '41 0F 28 29 41 0F 28 70 30 0F 28 CD'.\n"
            "   2) First 4 bytes ('41 0F 28 29' = movaps xmm5, [r9]) are xxxx6; xxxx7 starts 4 bytes later."
        ),
    },
    "xxxx7": {
        "features": "Full Clipping (Complete collision disable)",
        "search": (
            "1) AoB scan for: '41 0F 28 70 30 0F 28 CD' (movaps xmm6, [r8+30]; movaps xmm1, xmm5).\n"
            "   2) Located exactly 4 bytes AFTER Clipping (xxxx6)."
        ),
    },
    "xxxx8": {
        "features": "Automatic Map-ID detection (PvP protection / LWS4 / EoD / SotO map lists)",
        "search": (
            "1) Search current Map-ID (4-Byte Integer) in Cheat Engine -> change map -> filter new Map-ID.\n"
            "   2) Take the green static address in Gw2-64.exe (recognizable in code by 'C7 05 ?? ?? ?? ?? FF FF FF FF')."
        ),
    },
    "xxxx9": {
        "features": "Auto-Interact / Interaction detection ([F] key)",
        "search": (
            "1) Stand near an NPC/object with active [F] prompt and search 4-Byte value '30000' in Cheat Engine.\n"
            "   2) Walk away (prompt disappears) -> filter for '0' until the green static address remains."
        ),
    },
    "xxxx11": {
        "features": "Mount coordinates, Mount Speed & Mount Teleport",
        "search": (
            "1) Mount up, search mount coordinates (Float) in Cheat Engine -> pointer scan for green base address.\n"
            "   2) Or search disassembler for '48 83 EC 28 48 8D 0D ?? ?? ?? ?? E8' (+0x190 to target)."
        ),
    },
    "xxxx12": {
        "features": "Player Entity Pointer / Camera & Zoom Base (playerzom)",
        "search": (
            "1) AoB scan for: '03 48 8B 0D ?? ?? ?? ?? 48 89 6C 24 58 48' and calculate RIP target of 'mov rcx, [rip+...]'.\n"
            "   2) Alternatively search camera zoom distance (Float) in Cheat Engine -> static base pointer."
        ),
    },
    "xxxx13": {
        "features": "Clarity View: No Fog",
        "search": (
            "1) AoB scan for: 'F3 0F 11 5C 24 20 F3 0F' (movss [rsp+20], xmm3).\n"
            "   2) Located exactly 9 bytes AFTER Clear Surface (xxxx14)."
        ),
    },
    "xxxx14": {
        "features": "Clarity View: Clear Surface (Clear vision / underwater)",
        "search": (
            "1) AoB scan for: '0F 11 44 24 58 F3 0F 10' (movups [rsp+58], xmm0).\n"
            "   2) Located exactly 9 bytes BEFORE No Fog (xxxx13)."
        ),
    },
    "xxxx15": {
        "features": "Core ESP: Nametags (Player/NPC names through walls)",
        "search": (
            "1) AoB scan for: '0F 84 ?? ?? 00 00 0F 29 70 D8' (je +0x1xx; movaps [rax-28], xmm6).\n"
            "   2) Located in the ESP block ~0x13000 bytes BEFORE ESP View Distance (xxxx17)."
        ),
    },
    "xxxx16": {
        "features": "Core ESP: Full Brightness",
        "search": (
            "1) AoB scan for: 'F3 44 0F 10 2D ?? ?? ?? ?? F3 44 0F 10 1D ?? ?? ?? ?? F3 44 0F 10 15'.\n"
            "   2) The middle instruction ('F3 44 0F 10 1D ...', offset +9) is xxxx16; close to xxxx21 (Object ESP Name)."
        ),
    },
    "xxxx17": {
        "features": "ESP View Distance",
        "search": (
            "1) AoB scan for: 'F3 0F 5E DA F3 0F 10 15' (divss xmm3, xmm2; movss xmm2, [rip+...]).\n"
            "   2) Located ~0x2000 bytes BEFORE ESP HP/Level 1 (xxxx18)."
        ),
    },
    "xxxx18": {
        "features": "ESP HP / Level Display (Part 1)",
        "search": (
            "1) AoB scan for: '48 8B F9 74 25 E8 ?? ?? ?? ?? 48 8B 9F A0 00' (jump '74 25' at +3 is xxxx18).\n"
            "   2) Located between ESP View Distance (xxxx17) and Object ESP Name (xxxx21)."
        ),
    },
    "xxxx19": {
        "features": "ESP HP / Level Display (Part 2)",
        "search": (
            "1) AoB scan for: '52 20 85 C0 0F 84 ?? ?? 00 00 85 FF 0F 84' (first '0F 84' jump at +4 is xxxx19)."
        ),
    },
    "xxxx20": {
        "features": "Map Radar (All entities, Hostile +0xA8, Player +0x105)",
        "search": (
            "1) AoB scan for: '3B C6 74 05 48 3B DE 75'.\n"
            "   2) Cross-check: match+0xA8 must be '75 1D 0F 2F' and match+0x105 must be '85 C0 74 3B'."
        ),
    },
    "xxxx21": {
        "features": "Object ESP: Names (Nodes/Chests/Objects)",
        "search": (
            "1) AoB scan for: '85 ED 74 04 45 0F 28 C2 48 8B 03 48 8B CB' (jump '74 04' at +2 is xxxx21).\n"
            "   2) Located ~0x200 bytes BEFORE Object ESP HP (xxxx22)."
        ),
    },
    "xxxx22": {
        "features": "Object ESP: HP Display",
        "search": (
            "1) AoB scan for: '85 F6 74 AB C7 01 CD CC 4C 3D' (jump '74 AB' at +2 is xxxx22)."
        ),
    },
    "xxxx23": {
        "features": "Fishing: Angler Sense (Fishing holes permanently visible)",
        "search": (
            "1) AoB scan for: '04 00 20 00 75 77 33 C9 89 8B 2C 03 00 00' (jump '75 77' at +4 is xxxx23).\n"
            "   2) Located only ~0x275 bytes BEFORE Map Radar (xxxx20)."
        ),
    },
    "xxxx25": {
        "features": "Player HP / Health Bar Display & Auto-Heal Checks",
        "search": (
            "1) Search current HP (Float or 4-Byte) in Cheat Engine -> take damage -> filter HP.\n"
            "   2) Pointer scan for the green static base address in Gw2-64.exe."
        ),
    },
}

# ==============================================================================
# 5. Verified AoB Signatures for Automatic Patch Adaptation
# ==============================================================================
CODE_SIGNATURES = {
    "xxxx3":  ("F3 0F 58 49 08 85 D2 74 ?? F3 0F 59 49 3C F3 0F 10", 0, None),
    "xxxx4":  ("F3 0F 10 53 18 0F 28 C2", 0, None),
    "xxxx5":  ("F3 0F 58 49 08 85 D2 74 ?? F3 0F 59 49 3C F3 0F 10", 9, None),
    "xxxx6":  ("41 0F 28 29 41 0F 28 70 30 0F 28 CD", 0, None),
    "xxxx7":  ("41 0F 28 29 41 0F 28 70 30 0F 28 CD", 4, None),
    "xxxx13": ("0F 11 44 24 58 F3 0F 10 ?? F3 0F 11 5C 24 20 F3 0F", 9, None),
    "xxxx14": ("0F 11 44 24 58 F3 0F 10 ?? F3 0F 11 5C 24 20 F3 0F", 0, None),
    "xxxx15": ("0F 84 ?? ?? 00 00 0F 29 70 D8 E8", 0, None),
    "xxxx16": ("0F 10 25 ?? ?? ?? ?? F3 44 0F 10 2D ?? ?? ?? ?? F3 44 0F 10 1D ?? ?? ?? ?? F3 44 0F 10 15 ?? ?? ?? ?? F3 0F 10 3D ?? ?? ?? ?? 0F 29", 16, None),
    "xxxx17": ("F3 0F 5E DA F3 0F 10 15", 0, None),
    "xxxx18": ("48 8B F9 74 25 E8 ?? ?? ?? ?? 48 8B 9F A0 00", 3, None),
    "xxxx19": ("52 20 85 C0 0F 84 ?? ?? 00 00 85 FF 0F 84", 4, None),
    "xxxx20": ("3B C6 74 05 48 3B DE 75", 0, [(zzzz35, zzzz36, 4), (zzzz38, zzzz39, 4)]),
    "xxxx21": ("85 ED 74 04 45 0F 28 C2 48 8B 03 48 8B CB", 2, None),
    "xxxx22": ("85 F6 74 AB C7 01 CD CC 4C 3D 41 0F 28 CA", 2, None),
    "xxxx23": ("04 00 20 00 75 77 33 C9 89 8B 2C 03 00 00", 4, None),
}

POINTER_SIGNATURES = {
    "xxxx1":  ("48 8D 0D ?? ?? ?? ?? 48 8D 05 ?? ?? ?? ?? 48 89 05 ?? ?? ?? ?? 48 8D 05 ?? ?? ?? ?? 48 89 05 ?? ?? ?? ?? 48 8D 05 ?? ?? ?? ?? 48 89 05 ?? ?? ?? ?? 48 8D 05 ?? ?? ?? ?? 48 89 05 ?? ?? ?? ?? 48 8D 05 ?? ?? ?? ??", 3, 7, 0x38),
    "xxxx8":  ("8B C3 89 3D ?? ?? ?? ?? 48 8B 5C 24 30 48", 4, 8, 0x0),
    "xxxx9":  ("48 8D 54 24 38 48 8D 0D ?? ?? ?? ?? E8 ?? ?? ?? ?? 44 8B C0 48 8B 05 ?? ?? ?? ?? 4F 8D 0C 40 42 83 7C 88 08 00 74", 8, 12, 0x17C),
    "xxxx11": ("48 8D 0D ?? ?? ?? ?? E8 ?? ?? ?? ?? 48 8D 0D ?? ?? ?? ?? 48 83 C4 20 5B E9 ?? ?? ?? ?? 48 8B 0D ?? ?? ?? ??", 3, 7, 0xe8),
    "xxxx12": ("03 48 8B 0D ?? ?? ?? ?? 48 89 6C 24 58 48", 4, 8, 0x0),
    "xxxx25": ("48 89 05 ?? ?? ?? ?? E8 ?? ?? ?? ?? 8B D8 E8 ?? ?? ?? ?? 3B D8 75 07 E8 ?? ?? ?? ?? EB 05 E8 E6", 3, 7, 0x0),
}


# ==============================================================================
# 6. Runtime Offset Resolution
# ==============================================================================
def resolve_all_offsets():
    try:
        pm = pymem.Pymem("Gw2-64.exe")
        scanner = GW2PatternScanner(pm)
    except Exception as e:
        print(f"[CORE] Scanner inactive (GW2 not running? Using fallback offsets): {e}")
        return

    g = globals()
    ok_count = 0

    # 1. Validate & auto-scan xxxx2 (Skyscale startup check, 5-byte verification)
    sky_orig_bytes = b"\xf3\x0f\x11\x49\x04"   # movss [rcx+04], xmm1
    sky_patch_bytes = b"\x90\x90\x90\x90\x90"  # 5x nop

    cur_sky = pm.read_bytes(scanner.base + g["xxxx2"], 5)
    if cur_sky in (sky_orig_bytes, sky_patch_bytes):
        ok_count += 1
        print(f"[CORE] xxxx2  -> {hex(g['xxxx2'])} (5-byte verified)")
    else:
        cands = scanner.scan_all_matches(
            "0F 28 D9 0F 28 C1 F3 0F 5C C2 0F 2F C2 72 06 F3 0F 11 49 04 C3 F3 0F 11 59 04 C3"
        )
        if cands:
            best_cand = min(cands, key=lambda c: abs((c + 15) - g["xxxx2"])) + 15
            g["xxxx2"] = best_cand
            ok_count += 1
            print(f"[CORE] xxxx2  -> {hex(best_cand)} (Unique Skyscale Auto-Scan)")
        else:
            reason = f"Invalid bytes ({cur_sky.hex(' ').upper()} instead of F3 0F 11 49 04) & 0 AoB matches"
            failed_offsets.append(("xxxx2", reason, []))
            print(f"[CORE] xxxx2  -> ERROR ({reason})")

    # 2. Dynamic data pointers (incl. xxxx1, xxxx9, xxxx11)
    for var_name, (pat, disp_off, instr_len, delta) in POINTER_SIGNATURES.items():
        addr, status, _ = scanner.diagnose_rip_pointer(pat, disp_off, instr_len, delta)
        if addr:
            g[var_name] = addr
            ok_count += 1
            extra_info = f" (Value={pm.read_int(scanner.base + addr)})" if var_name == "xxxx9" else ""
            print(f"[CORE] {var_name:<6} -> {hex(addr)}{extra_info}")
        else:
            print(f"[CORE] {var_name:<6} -> ERROR ({status}) | Fallback: {hex(g[var_name])}")

    # 3. Dynamic code patches
    for var_name, (pat, patch_off, extra) in CODE_SIGNATURES.items():
        addr, status, _ = scanner.diagnose_code_offset(pat, patch_off, extra)
        if addr:
            g[var_name] = addr
            ok_count += 1
            print(f"[CORE] {var_name:<6} -> {hex(addr)}")
        else:
            print(f"[CORE] {var_name:<6} -> ERROR ({status}) | Fallback: {hex(g[var_name])}")

    # 3b. Dynamic capture for xxxx15 (nametagori / nametagmod) to prevent jump-offset drift
    try:
        cur15 = pm.read_bytes(scanner.base + g["xxxx15"], 8)
        if cur15[:2] == b"\x0f\x84":
            g["zzzz3"] = int.from_bytes(cur15, "little")
            # 6x NOP + keep trailing 2 bytes (0F 29)
            g["zzzz4"] = int.from_bytes(b"\x90" * 6 + cur15[6:8], "little")
            print(f"[CORE] xxxx15 bytes captured -> zzzz3={hex(g['zzzz3'])}, zzzz4={hex(g['zzzz4'])}")
    except Exception as e:
        print(f"[CORE] xxxx15 byte capture skipped: {e}")

    # 3c. Dynamic capture for xxxx16 (espbrightori / espbrightmod)
    try:
        cur16 = pm.read_bytes(scanner.base + g["xxxx16"], 8)
        if cur16[:5] == b"\xf3\x44\x0f\x10\x1d":
            g["zzzz5"] = int.from_bytes(cur16, "little")
            g["zzzz6"] = g["zzzz5"] + 0x40000000000
            print(f"[CORE] xxxx16 bytes captured -> zzzz5={hex(g['zzzz5'])}, zzzz6={hex(g['zzzz6'])}")
    except Exception as e:
        print(f"[CORE] xxxx16 byte capture skipped: {e}")

    # 4. Dynamic structure shift check for movement offsets (xxxx30 - xxxx35)
    try:
        ptr = pm.read_ulonglong(scanner.base + g["xxxx1"])
        for off in (152, 56, 80):
            ptr = pm.read_ulonglong(ptr + off)

        base_grav = g["xxxx30"][-1]  # Default: 724
        if abs(pm.read_float(ptr + base_grav) - (-40.625)) >= 0.01:
            for test_off in range(500, 1050, 4):
                if abs(pm.read_float(ptr + test_off) - (-40.625)) < 0.01:
                    spd = pm.read_float(ptr + test_off + 36)
                    if 8.5 <= spd <= 15.0:
                        shift = test_off - base_grav
                        for var in ("xxxx30", "xxxx31", "xxxx32", "xxxx33", "xxxx34", "xxxx35"):
                            g[var][-1] += shift
                        print(f"[CORE] Movement shift detected ({shift:+d} bytes) -> xxxx30..35 adjusted.")
                        break
    except Exception:
        pass

    # 5. Prevent fatal UI Math.h(330) assertion crash when Entity ESP + Show Ally Names exceed [0.0f, 1.0f]
    try:
        math_assert_sig = (
            "41 B8 4A 01 00 00 48 8D 15 ?? ?? ?? ?? 48 8D 0D ?? ?? ?? ??"
        )
        m_hits = scanner.scan_all_matches(math_assert_sig)
        nop5 = bytes([0x90]) * 5
        patched = 0
        for hit in m_hits:
            call_addr = scanner.base + hit + 20
            cur_call = pm.read_bytes(call_addr, 5)
            if cur_call[0] == 0xE8:
                pm.write_bytes(call_addr, nop5, 5)
                patched += 1
            elif cur_call == nop5:
                patched += 1
        print(f"[CORE] Math.h(330) assert guard active on {patched}/{len(m_hits)} site(s)")
    except Exception as e:
        print(f"[CORE] Math.h(330) assert guard skipped: {e}")

    total = 1 + len(POINTER_SIGNATURES) + len(CODE_SIGNATURES)
    print(f"\n[CORE] Overall status: {ok_count}/{total} offsets ready.")


resolve_all_offsets()