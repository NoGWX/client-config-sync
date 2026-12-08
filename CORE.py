# SIG:76182eaa47cd50ffe9a1c85ae1ab440367e88c964d062b6c18a82a449538bdfc
import hashlib
import os
import sys
import psutil
import pymem
from win32api import GetFileVersionInfo, HIWORD, LOWORD
from pattern_scanner import GW2PatternScanner

# Aktuelle Offsets (dienen gleichzeitig als Fallback)
xxxx1 = 0x026796D0   # base_core_address
xxxx2 = 0x1277618    # skyscalegreenbaraddress
xxxx3 = 0x14364BB    # griffoninstaboostaddress
xxxx4 = 0x12344A6    # fishingmasteraddress
xxxx5 = 0x14364C4    # skiffmasteraddress
xxxx6 = 0x15C5AB9    # clippingaddress
xxxx7 = 0x15C5ABD    # fullclippingaddress
xxxx8 = 0x2564730    # map_addr
xxxx9 = 0x28AFC9C    # interacting
xxxx10 = 30000       # interacting_value
xxxx11 = 0x028BCF70  # mountzom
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
xxxx24 = 0x0         # proskiff (ungenutzt)
xxxx25 = 0x028B0D98  # life_base_addr

#################
zzzz1 = 8493291127782557243
zzzz2 = 8493291127782555705
zzzz3 = 2958583480223761423
zzzz4 = 2958583480223892751
zzzz5 = 6368300004646274291
zzzz6 = 6368304402692785395
zzzz7 = 1517730614438924275
zzzz8 = 1517730614455701491
zzzz9 = 1140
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

# Diagnose-Wissensdatenbank (wird nur im Admin-Report verwendet)
OFFSET_METADATA = {
    "xxxx1": {
        "features": "Spieler-Koordinaten, Teleport, Fly/NoClip-Bewegung, Speedhack, Map-Teleport",
        "search": (
            "1) In Cheat Engine Spieler-X-Koordinate (Float) suchen -> 'Find out what accesses this address'.\n"
            "   2) Pointer-Scan auf die Basisadresse bis zu einer grünen statischen Adresse in Gw2-64.exe.\n"
            "   3) Alternativ im Disassembler nach '48 8D 0D ?? ?? ?? ?? 48 8D 05 ?? ?? ?? ?? 48 89 05' suchen (+0x38 auf das Ziel addieren)."
        ),
    },
    "xxxx2": {
        "features": "KRITISCHER START-CHECK (blockiert GW2X-Start!) + Skyscale unendliche Energie",
        "search": (
            "1) AoB-Scan in Cheat Engine nach: 'F3 0F 11 49 04 C3 F3 0F 11 59 04 C3' (liefert meist 2 Treffer).\n"
            "   2) Den Treffer nahe am alten Offset nehmen (Start-Bytes sind 'F3 0F', gepatcht '90 90').\n"
            "   3) Oder im Spiel Skyscale-Ausdauerbalken (Float) suchen -> 'Find out what writes' -> 'movss [rcx+04], xmm1' (F3 0F 11 49 04)."
        ),
    },
    "xxxx3": {
        "features": "Griffon Insta-Boost & Rollkäfer (Beetle) Boost",
        "search": (
            "1) AoB-Scan nach Original-Bytes: 'F3 0F 58 49 08 85 D2 74' (addss xmm1, [rcx+08]; test edx, edx; je ...).\n"
            "   2) Liegt immer exakt 9 Bytes VOR Skiff Max Speed (xxxx5) in derselben Funktion."
        ),
    },
    "xxxx4": {
        "features": "Pro Fishing (Sofort-Fang / Angel-Minigame)",
        "search": (
            "1) AoB-Scan nach Original-Bytes: 'F3 0F 10 53 18 0F 28 C2' (movss xmm2, [rbx+18]; movaps xmm0, xmm2).\n"
            "   2) Falls nicht gefunden: 'F3 0F 10 53 18' suchen und auf 'movaps xmm0, xmm2' danach achten."
        ),
    },
    "xxxx5": {
        "features": "Skiff Max Speed (Boot-Geschwindigkeit)",
        "search": (
            "1) AoB-Scan nach Original-Bytes: 'F3 0F 59 49 3C F3 0F 10' (mulss xmm1, [rcx+3C]).\n"
            "   2) Liegt immer exakt 9 Bytes HINTER Griffon/Beetle Boost (xxxx3)."
        ),
    },
    "xxxx6": {
        "features": "Clipping (Durch Wände/Objekte gehen)",
        "search": (
            "1) AoB-Scan nach kombiniertem Block: '41 0F 28 29 41 0F 28 70 30 0F 28 CD'.\n"
            "   2) Die ersten 4 Bytes ('41 0F 28 29' = movaps xmm5, [r9]) sind xxxx6; 4 Bytes dahinter beginnt xxxx7."
        ),
    },
    "xxxx7": {
        "features": "Full Clipping (Komplette Kollisions-Deaktivierung)",
        "search": (
            "1) AoB-Scan nach: '41 0F 28 70 30 0F 28 CD' (movaps xmm6, [r8+30]; movaps xmm1, xmm5).\n"
            "   2) Liegt exakt 4 Bytes HINTER Clipping (xxxx6)."
        ),
    },
    "xxxx8": {
        "features": "Automatische Map-ID-Erkennung (PvP-Schutz / LWS4 / EoD / SotO Map-Listen)",
        "search": (
            "1) In Cheat Engine aktuelle Map-ID (4-Byte Integer) suchen -> Karte wechseln -> neue Map-ID suchen.\n"
            "   2) Grüne statische Adresse in Gw2-64.exe übernehmen (im Code erkennbar an 'C7 05 ?? ?? ?? ?? FF FF FF FF')."
        ),
    },
    "xxxx9": {
        "features": "Auto-Interact / Interaktions-Erkennung ([F]-Taste)",
        "search": (
            "1) In Cheat Engine vor einem NPC/Objekt mit aktivem [F]-Prompt nach 4-Byte-Wert '30000' suchen.\n"
            "   2) Weglaufen (Prompt verschwindet) -> nach '0' filtern, bis die grüne statische Adresse übrig bleibt."
        ),
    },
    "xxxx11": {
        "features": "Mount-Koordinaten, Mount-Speed & Mount-Teleport",
        "search": (
            "1) Aufsitzen, in Cheat Engine Mount-Koordinaten (Float) suchen -> Pointer-Scan auf grüne Basisadresse.\n"
            "   2) Oder im Disassembler nach '48 83 EC 28 48 8D 0D ?? ?? ?? ?? E8' suchen (+0x190 zum Ziel addieren)."
        ),
    },
    "xxxx12": {
        "features": "Player-Entity-Pointer / Kamera- & Zoom-Basis (playerzom)",
        "search": (
            "1) AoB-Scan nach: '03 48 8B 0D ?? ?? ?? ?? 48 89 6C 24 58 48' und RIP-Ziel der 'mov rcx, [rip+...]' berechnen.\n"
            "   2) Alternativ Kamera-Zoom-Distanz (Float) in Cheat Engine suchen -> statischer Basis-Pointer."
        ),
    },
    "xxxx13": {
        "features": "Clarity View: No Fog (Nebel entfernen)",
        "search": (
            "1) AoB-Scan nach: 'F3 0F 11 5C 24 20 F3 0F' (movss [rsp+20], xmm3).\n"
            "   2) Liegt exakt 9 Bytes HINTER Clear Surface (xxxx14)."
        ),
    },
    "xxxx14": {
        "features": "Clarity View: Clear Surface (Klare Sicht / Unterwasser)",
        "search": (
            "1) AoB-Scan nach: '0F 11 44 24 58 F3 0F 10' (movups [rsp+58], xmm0).\n"
            "   2) Liegt exakt 9 Bytes VOR No Fog (xxxx13)."
        ),
    },
    "xxxx15": {
        "features": "Core ESP: Nametags (Spieler-/NPC-Namen durch Wände)",
        "search": (
            "1) AoB-Scan nach: '0F 84 ?? ?? 00 00 0F 29 70 D8' (je +0x1xx; movaps [rax-28], xmm6).\n"
            "   2) Liegt im ESP-Block ca. 0x13000 Bytes VOR ESP View Distance (xxxx17)."
        ),
    },
    "xxxx16": {
        "features": "Core ESP: Full Brightness / Helligkeit",
        "search": (
            "1) AoB-Scan nach: 'F3 44 0F 10 2D ?? ?? ?? ?? F3 44 0F 10 1D ?? ?? ?? ?? F3 44 0F 10 15'.\n"
            "   2) Der mittlere Befehl ('F3 44 0F 10 1D ...', Offset +9) ist xxxx16; liegt nahe xxxx21 (Object ESP Name)."
        ),
    },
    "xxxx17": {
        "features": "ESP View Distance (ESP-Sichtweite)",
        "search": (
            "1) AoB-Scan nach: 'F3 0F 5E DA F3 0F 10 15' (divss xmm3, xmm2; movss xmm2, [rip+...]).\n"
            "   2) Liegt ca. 0x2000 Bytes VOR ESP HP/Level 1 (xxxx18)."
        ),
    },
    "xxxx18": {
        "features": "ESP HP / Level Anzeige (Teil 1)",
        "search": (
            "1) AoB-Scan nach: '48 8B F9 74 25 E8 ?? ?? ?? ?? 48 8B 9F A0 00' (der Sprung '74 25' bei +3 ist xxxx18).\n"
            "   2) Liegt zwischen ESP View Distance (xxxx17) und Object ESP Name (xxxx21)."
        ),
    },
    "xxxx19": {
        "features": "ESP HP / Level Anzeige (Teil 2)",
        "search": (
            "1) AoB-Scan nach: '52 20 85 C0 0F 84 ?? ?? 00 00 85 FF 0F 84' (der erste '0F 84' Sprung bei +4 ist xxxx19)."
        ),
    },
    "xxxx20": {
        "features": "Map Radar (Alle Einheiten, Hostile +0xA8, Spieler +0x105)",
        "search": (
            "1) AoB-Scan nach: '3B C6 74 05 48 3B DE 75'.\n"
            "   2) Gegenprüfung: Bei Treffer+0xA8 muss '75 1D 0F 2F' und bei Treffer+0x105 muss '85 C0 74 3B' stehen."
        ),
    },
    "xxxx21": {
        "features": "Object ESP: Namen (Ressourcen/Truhen/Objekte)",
        "search": (
            "1) AoB-Scan nach: '85 ED 74 04 45 0F 28 C2 48 8B 03 48 8B CB' (der Sprung '74 04' bei +2 ist xxxx21).\n"
            "   2) Liegt ca. 0x200 Bytes VOR Object ESP HP (xxxx22)."
        ),
    },
    "xxxx22": {
        "features": "Object ESP: HP-Anzeige",
        "search": (
            "1) AoB-Scan nach: '85 F6 74 AB C7 01 CD CC 4C 3D' (der Sprung '74 AB' bei +2 ist xxxx22)."
        ),
    },
    "xxxx23": {
        "features": "Fishing: Angler Sense (Fischschwärme dauerhaft sichtbar)",
        "search": (
            "1) AoB-Scan nach: '04 00 20 00 75 77 33 C9 89 8B 2C 03 00 00' (der Sprung '75 77' bei +4 ist xxxx23).\n"
            "   2) Liegt nur ca. 0x275 Bytes VOR Map Radar (xxxx20)."
        ),
    },
    "xxxx25": {
        "features": "Spieler-HP / Lebensbalken-Anzeige & Auto-Heal-Checks",
        "search": (
            "1) In Cheat Engine aktuelle HP (Float oder 4-Byte) suchen -> Schaden nehmen -> HP filtern.\n"
            "   2) Pointer-Scan auf die grüne statische Basisadresse in Gw2-64.exe."
        ),
    },
}

# Verifizierte AoB-Signaturen für automatische Patch-Anpassung:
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
    "xxxx1":  ("48 8D 0D ?? ?? ?? ?? 48 8D 05 ?? ?? ?? ?? 48 89 05 ?? ?? ?? ?? 48 8D 05 ?? ?? ?? ?? 48 89 05 EF", 3, 7, 0x38),
    "xxxx8":  ("8B C3 89 3D ?? ?? ?? ?? 48 8B 5C 24 30 48", 4, 8, 0x0),
    "xxxx11": ("48 8D 0D ?? ?? ?? ?? E8 ?? ?? ?? ?? 48 8D 0D ?? ?? ?? ?? 48 83 C4 28 E9 ?? ?? ?? ?? 48 83 EC 28 E8 ?? ?? ?? ?? B9 01 00 00 00 66 89 05 8D 14 6A", 3, 7, 0x190),
    "xxxx12": ("03 48 8B 0D ?? ?? ?? ?? 48 89 6C 24 58 48", 4, 8, 0x0),
    "xxxx25": ("48 89 05 ?? ?? ?? ?? E8 ?? ?? ?? ?? 8B D8 E8 ?? ?? ?? ?? 3B D8 75 07 E8 ?? ?? ?? ?? EB 05 E8 E6", 3, 7, 0x0),
}


def _write_error_report(failed_offsets: list[tuple[str, str, list[int]]], scanner: GW2PatternScanner, g: dict):
    # Sicherheits-Check: Report wird NUR auf dem Admin-PC erzeugt!
    current_id = str(g.get("device_ids", "")).encode("utf-8")
    expected_admin_hash = g.get("ADMIN_HWID_HASH", "")
    if not expected_admin_hash or hashlib.sha256(current_id).hexdigest() != expected_admin_hash:
        return

    if getattr(sys, "frozen", False):
        base_dir = os.path.dirname(sys.executable)
    else:
        base_dir = os.path.dirname(os.path.abspath(globals().get("__file__", "CORE.py")))

    report_path = os.path.join(base_dir, "UPDATE_REPORT.txt")
    if not failed_offsets:
        if os.path.exists(report_path):
            os.remove(report_path)
        return

    lines = [
        "=" * 84,
        f"GW2X UPDATE-DIAGNOSE (Build {versionnow}) - {len(failed_offsets)} Offset(s) betroffen",
        "=" * 84,
        "",
    ]

    for var_name, reason, candidates in failed_offsets:
        meta = OFFSET_METADATA.get(var_name, {"features": "Unbekannt", "search": "-"})
        old_addr = g.get(var_name, 0)
        lines.append(f"[{var_name}] (Alter Offset: {hex(old_addr)})")
        lines.append(f"  Status / Ursache   : {reason}")
        lines.append(f"  Betroffene Features: {meta['features']}")
        if candidates:
            lines.append("  Gefundene Kandidaten (am nächsten zum alten Offset prüfen!):")
            for c in candidates[:5]:
                diff = c - old_addr
                lines.append(f"    -> {hex(c)} (Abstand zum alten Offset: {diff:+#x}) | Bytes: {scanner.dump_bytes(c, 12)}")
        lines.append("  Such-Anleitung:")
        lines.append(f"   {meta['search']}")
        lines.append("-" * 84)

    report_text = "\n".join(lines)
    print("\n" + report_text)
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(report_text)
    print(f"\n[CORE] Detaillierte Reparatur-Anleitung gespeichert unter: {report_path}")


def resolve_all_offsets():
    try:
        pm = pymem.Pymem("Gw2-64.exe")
        scanner = GW2PatternScanner(pm)
    except Exception as e:
        print(f"[CORE] Scanner nicht aktiv (GW2 läuft nicht? Nutze Fallback-Offsets): {e}")
        return

    g = globals()
    failed_offsets: list[tuple[str, str, list[int]]] = []
    ok_count = 0

    # 1. Validierung & Auto-Scan von xxxx2 (Skyscale Start-Check, 5-Byte-Prüfung)
    sky_orig_bytes = b"\xf3\x0f\x11\x49\x04"      # movss [rcx+04], xmm1
    sky_patch_bytes = b"\x90\x90\x90\x90\x90"     # 5x nop

    cur_sky = pm.read_bytes(scanner.base + g["xxxx2"], 5)
    if cur_sky in (sky_orig_bytes, sky_patch_bytes):
        ok_count += 1
        print(f"[CORE] xxxx2  -> {hex(g['xxxx2'])} (5-Byte verifiziert)")
    else:
        cands = scanner.scan_all_matches("F3 0F 11 49 04 C3 F3 0F 11 59 04 C3 CC CC CC CC CC")
        if not cands:
            cands = scanner.scan_all_matches("F3 0F 11 49 04 C3 F3 0F 11 59 04 C3")

        if cands:
            best_cand = min(cands, key=lambda c: abs(c - g["xxxx2"]))
            g["xxxx2"] = best_cand
            ok_count += 1
            print(f"[CORE] xxxx2  -> {hex(best_cand)} (Auto-Scan aus {len(cands)} Treffern)")
        else:
            reason = f"Bytes ungültig ({cur_sky.hex(' ').upper()} statt F3 0F 11 49 04) & 0 AoB-Treffer"
            failed_offsets.append(("xxxx2", reason, []))
            print(f"[CORE] xxxx2  -> FEHLER ({reason})")

    # 2. Plausibilitätsprüfung von xxxx9 (Interacting)
    cur_interact = pm.read_int(scanner.base + g["xxxx9"])
    if 0 <= cur_interact <= 100000:
        ok_count += 1
        print(f"[CORE] xxxx9  -> {hex(g['xxxx9'])} (plausibel, Wert={cur_interact})")
    else:
        reason = f"Unplausibler Wert ({cur_interact} statt 0/30000)"
        failed_offsets.append(("xxxx9", reason, []))
        print(f"[CORE] xxxx9  -> FEHLER ({reason})")

    # 3. Dynamische Daten-Pointer
    for var_name, (pat, disp_off, instr_len, delta) in POINTER_SIGNATURES.items():
        addr, status, cands = scanner.diagnose_rip_pointer(pat, disp_off, instr_len, delta)
        if addr:
            g[var_name] = addr
            ok_count += 1
            print(f"[CORE] {var_name:<6} -> {hex(addr)}")
        else:
            failed_offsets.append((var_name, status, cands))
            print(f"[CORE] {var_name:<6} -> FEHLER ({status}) | Fallback: {hex(g[var_name])}")

    # 4. Dynamische Code-Patches
    for var_name, (pat, patch_off, extra) in CODE_SIGNATURES.items():
        addr, status, cands = scanner.diagnose_code_offset(pat, patch_off, extra)
        if addr:
            g[var_name] = addr
            ok_count += 1
            print(f"[CORE] {var_name:<6} -> {hex(addr)}")
        else:
            failed_offsets.append((var_name, status, cands))
            print(f"[CORE] {var_name:<6} -> FEHLER ({status}) | Fallback: {hex(g[var_name])}")

    total = 2 + len(POINTER_SIGNATURES) + len(CODE_SIGNATURES)
    print(f"\n[CORE] Gesamtstatus: {ok_count}/{total} Offsets einsatzbereit.")
    _write_error_report(failed_offsets, scanner, g)


resolve_all_offsets()