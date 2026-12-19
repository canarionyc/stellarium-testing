# Mithras Archaeoastronomy Study - Handoff README

Last updated: 2026-12-19

This folder (`H:\My Drive\Mithras`) is the Google Drive handoff inbox/outbox for the **Mithras** archaeoastronomy study. The local Git repository at `C:\dev\stellarium-testing\Mithras` is the version-controlled source of truth.

---

## 1. File Inventory

| File / Folder | Purpose | Status |
| :--- | :--- | :--- |
| `Mithras_Module1_Sky_Tour.ssc` | 4-part (5-scene) overview tour: Age of Taurus (~3000 BCE, Tarsus), 150 CE precession into Aries (Rome), May 2, 150 CE spring sky (Insler/Beck), Nemrud Dagh Lion Horoscope (July 7, 62 BCE). | Patched for Stellarium 26.3 |
| `Mithras_Beck_StarTalk_Harmony_Model.ssc` | 4-scene Roger Beck / Stanley Insler model (Porphyry's cave geometry, living Roman spring sky, solar domicile / lunar exaltation, Taurus/Scorpius opposition). | Patched for Stellarium 26.3 |
| `Mithras_Ulansey_Precession_Model.ssc` | 4-scene David Ulansey precession model (~2500 BCE Perseus over Taurus, equatorial Tauroctony band, summer solstice in Leo, 128 BCE Hipparchus shift). | Patched for Stellarium 26.3 |
| `Mithras_Module1_Origins_Theogony.kml` | Geographic companion for Module 1 sites (Hara Berezaiti, Hattusa, Babylon, Dascylium, Nemrud Dagh, etc.). | Ready |
| `Stellarium Setup` (Google Doc) | Notes on ArchaeoLines, Scenery3D, downloadable scenes, and custom mithraeum `.obj` imports. | Drive-only virtual doc |
| `Mithras Study - Module 1 Origins & Theogony` | Google Earth project stub linked to the KML. | Drive-only virtual file |
| `Snapshots/*.svg` | 13 mobile-optimized vector SVG sky maps (5 Tour + 4 Beck + 4 Ulansey) generated from live Stellarium 26.3 ephemeris/precession data. **No PNG copies.** | Synced |

---

## 2. Stellarium 26.3 Scripting Rules (Important for Future `.ssc` Files)

When generating or updating `.ssc` scripts for this desktop:

1. **Cardinal points API name (breaking change):**
   - USE: `LandscapeMgr.setFlagCardinalPoints(true)` / `(false)` (singular `Cardinal`).
   - DO NOT USE: `LandscapeMgr.setFlagCardinalsPoints(...)` (plural — errors in Stellarium 26.3).
2. **Sky culture IDs:**
   - `"western"` was removed/renamed in Stellarium 26.3.
   - Available relevant IDs: `"modern"`, `"greek_farnese"`, `"greek_almagest"`, `"greek_leidenAratea"`, `"babylonian_seleucid"`, `"babylonian_mulapin"`.
   - Wrap `core.setSkyCulture(...)` in `try { ... } catch (e) {}` so it gracefully falls back to `"modern"`.
3. **Coordinate argument order:**
   - `core.setObserverLocation(longitude, latitude, altitude, duration, name, planet)` takes **longitude first**, then **latitude**.
4. **Precession accuracy:**
   - Always use **of-date** lines (`GridLinesMgr.setFlagEquatorLine(true)`, `setFlagEclipticLine(true)`, `setFlagEquinoxPoints(true)`, `setFlagSolsticePoints(true)`) and keep `setFlagEquatorJ2000Line(false)` and `setFlagEclipticJ2000Line(false)`.
5. **Local script deployment:**
   - Deployed copies live in `C:\Users\tglla\AppData\Roaming\Stellarium\scripts\` (visible in `F2 -> Scripts` and RemoteControl web UI after restarting Stellarium).

---

## 3. Desktop Environment State

- **Stellarium:** `v26.3` (`qt6-win64`) on Windows 11 Pro (`C:\Program Files\Stellarium\stellarium.exe`).
- **Enabled plugins** (`%APPDATA%\Stellarium\config.ini`):
  - `ArchaeoLines = true`
  - `Scenery3d = true`
  - `RemoteControl = true` (`autostart = true`, `port = 8090`, `use_password = false`)
- **MCP Server:** `stellarium-mcp` (`v0.2.0`, `Alfredao/stellarium-mcp`) installed via `fnm` Node `v24.13.1` and registered in `C:\Users\tglla\.gemini\config\mcp_config.json` targeting `localhost:8090`.
- **Web Dashboard & Tailscale:** RemoteControl UI is live at `http://localhost:8090` (or `http://<desktop-tailscale-name>:8090` over Tailscale VPN when away).
- **Editor LSP (local repo):** `.ssc` mapped to `javascript` with `Mithras/stellarium.d.ts` and `Mithras/jsconfig.json` (kept local to Git; excluded from Drive sync).

---

## 4. Sync & SVG Regeneration Workflow

Run from `C:\dev\stellarium-testing`:

```powershell
# Pull new Gemini-generated files from Drive into local Git repo
.\scripts\Sync-Mithras.ps1 -Direction Pull

# Push local Mithras/ (including Snapshots/*.svg) back to Drive
.\scripts\Sync-Mithras.ps1 -Direction Push

# Push to Drive AND deploy *.ssc into %APPDATA%\Stellarium\scripts
.\scripts\Sync-Mithras.ps1 -Direction Push -AlsoStellariumScripts

# Two-way newer-wins sync (no deletes)
.\scripts\Sync-Mithras.ps1 -Direction Both

# Override remote folder when relocating Mithras in Drive
.\scripts\Sync-Mithras.ps1 -RemoteDir "Studies\Mithras"

# Regenerate all 13 mobile vector SVG snapshots (requires Stellarium running)
python .\scripts\generate_mithras_svgs.py
```

Notes:
- `Sync-Mithras.ps1` uses an allowlist (`*.ssc, *.kml, *.svg, *.ini, *.obj, *.mtl, *.md, *.txt`) so Drive virtual files (`.gdoc`, Google Earth stubs) and local `jsconfig.json` / `.git` are never mixed.
- Keep `*.svg` as the sole visual output format (do not generate PNG copies).

---

## 5. Suggested Next Steps

1. Test switching sky culture to `"greek_farnese"` or `"greek_almagest"` in historical scenes (closer to classical Greco-Roman iconography).
2. Add Module 2+ `.ssc` scripts following the Section 2 API rules, then add their scene specs to `scripts/generate_mithras_svgs.py` to produce matching mobile SVG snapshots.
3. Import a Scenery3D mithraeum reconstruction (`.obj` + `.mtl` + `scenery3d.ini`, e.g. from Blender/Rhino or the AOROC Sketchfab scan noted in `Stellarium Setup`) into `C:\Program Files\Stellarium\scenery3d\` or `%APPDATA%\Stellarium\scenery3d\` for shadow/light-shaft checks.
4. Commit `Mithras/` and `scripts/` in `C:\dev\stellarium-testing` when ready (leaving `*.gdoc` and `.git` separated).
