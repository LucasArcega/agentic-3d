# Anatomy for figures (statues)

A figure statue is a stylized human body: the base, the bony landmarks and the muscle masses are human; what changes
is the surface (stone planes) and the proportion (measured on the reference and on the Egyptian canon). Usage rule in
`.claude/rules/staged-match.md` §7. Research of 2026-12-13 (4 agents: skills, texts, videos, meshes).

## Installed skills (`.claude/skills/`, each with `ORIGEM.md` and `LICENSE`, all MIT)

| Skill | Purpose | Mode |
|---|---|---|
| `scenario-blender-sculpting` (+ `scenario-blender-expert`) | **Sculpting by script**: `bx_sculpt.py` reproduces the brushes (draw, clay, crease, pinch, flatten, scrape, grab, mask) in numpy directly on the mesh; plane cuts (`plane_cut`, `corner_cut`), SDF (`smin`, `sd_*`), stage reports (`stage_report`, `form_report`), head guides (`head_guides`), long-lens render. Muscle becomes geometry, not a map | No window (tested on 4.5) |
| `blender-sculpting` (+ `blender-core`) | `sculpt_ops` (remesh, symmetrize, multires, inflate, detail, smooth, apply) through `run_in_blender.py`; human proportion table and face landmarks; Multires operators (`multires_reshape`, `multires_rebuild_subdiv`) | No window (tested on 4.5) |
| `blender-character-rigging` | `stress_poses`, `rig_check`: a joint that collapses (MPFB elbow) | No window |
| `blender-retopology-uv`, `blender-texture-baking` | Retopology (quadriflow gives about half the requested triangles) and high-to-low bake | No window |
| `blender-asset-qa`, `blender-interchange-qa` | Open mesh, normals, islands; re-imports the `.glb` and compares it with the source (catches a swapped material name) | No window |
| `blender-workflow-recipes` | Order of stages for a complete character | Text |
| `character-artist`, `sculpting` (arjun988) | Face topology checklist and brushes | Blender with window via MCP; generic content |

Base command: `BLENDER_EXE="C:/Program Files/Blender Foundation/Blender 4.5/blender.exe" python
.claude/skills/blender-core/scripts/run_in_blender.py --list` (the skills target 5.2; on 4.5 `sculpt_ops` and
`bx_sculpt` ran without errors). `bx_sculpt` is imported directly in a Blender script (`sys.path.append(<skill>/scripts)`).

**Windowless pitfall:** in `-b`, `sculpt.symmetrize`, `mesh_filter`, `mask_flood_fill`, face set creation and
`voxel_remesh` inside Sculpt mode crash Blender, and `sculpt.brush_stroke`/`trim` fail the poll. Use
`bx_sculpt` (numpy), symmetry in Edit mode, `object.voxel_remesh`, `quadriflow_remesh` and Multires operators.

Not installed (to decide): `makehumancommunity/mpfb-mcp` (official MPFB MCP, GPL-3, Blender with window; Rigify hand
pose, targets, Godot export), `VGCLUB/facefit-mpfb` (GPL-3, fits about 48 MPFB face controls to a photo through
MediaPipe landmarks, no window, prototype).

## Egyptian canon (for checking figures)

Sources: Robins, *Proportion and Style in Ancient Egyptian Art* (1994, paid; loan on archive.org
`proportionstylei0000robi`), per-period summary in encyclopedia.com "Grid Systems (Visual Art)", OpenLearn
(Open University) section 5.1, Wikipedia "Artistic canons of body proportions".

| Landmark (standing figure) | Old/Middle Kingdom (18 squares) | Late Period (21 squares) |
|---|---|---|
| Sole → hairline | 18 (top of head ~19) | 21 (square = 5/6 of the old one = 1 palm) |
| Top of knee | 6 | 7 |
| Base of buttocks | 9 | 11 |
| Lower back/waist | 11 (New Kingdom 12) | 13 |
| Neck-shoulder junction | 16 | 19 |
| Elbow | 12 (Narmer), 9 (Middle Kingdom) | — |
| Shoulder width | ~6 (man, Middle Kingdom), 5 (New Kingdom); woman 4–5 | — |
| Arm length | 5 | 6 |

- Seated: 14 squares from sole to hair. Navel ~line 10–11 (Iversen: 11). Royal cubit ≈ 0.523 m = 7 palms.
- A standing man advances the **left** foot; a woman has her feet together. The grid was a guide, not a mold: it varied within the same tomb.
- Test ratios on the MPFB body scaled to 18 units (sole → hair): knee 1/3, neck-shoulder 8/9. Expect higher shoulders
  and longer legs than the Western 8-head ideal. New Kingdom vs Late Period: the knee, lower back and
  buttocks drop; decide the period of the reference before measuring.

## Human landmarks (base before the canon)

| | Value |
|---|---|
| Heads of height | realistic 7.5; heroic 8–9; head ≈ 0.22–0.23 m on a 1.75 m adult |
| Verticals (8 heads) | chin 1, nipples 2, navel 3, groin 4, mid-thigh 5, knee 6; half the height = pubis |
| Arm | arm span ≈ height; elbow at the waist, wrist at the groin, fingertips at mid-thigh |
| Widths | shoulders ≈ 2 heads (man), 1.75 (woman); hips 1.5 (man), 1.75–2 (woman) |
| Hand / foot | hand ≈ height of the face (chin → hairline); foot ≈ forearm |
| Face | eyes at half the head, one eye width between them; base of the nose halfway between brow → chin; mouth at 1/3 from nose to chin; mouth corners under the pupils; ear from the brow to the base of the nose; head width ≈ height/1.5; jaw 0.90–1.00 × the cheekbone width; nose bridge = inner distance between the eyes |
| Reading | moving the mouth corner 1/8 of the mouth width reads; 1/30 disappears |

Order of form (applies to stone): masses and tilts (rib cage, pelvis, skull) → declared planes (edge cut, then
softened) → muscle groups and bony landmarks (clavicle, iliac crest, patella, elbow) → only then
surface. A wrong primary form cannot be saved with detail.

## Sources to study

**Public-domain texts (archive.org, OCR in `djvu.txt` for search):** Thomson, *A Handbook of Anatomy for Art
Students* (1915, `handbookofanatom00thom_0`); Duval, *Artistic Anatomy* (1905, `cu31924030666790`); Bridgman,
*Constructive Anatomy* (1920, `cu31924014504371`, simplification into blocks); Fripp & Thompson, *Human Anatomy for Art
Students* (1911/1920). OpenStax *Anatomy and Physiology 2e* (CC BY) for landmark names. Loomis and the Dover
editions of Schider/Richer: treat as protected (ratios only, which are not copyrightable).

**Videos (narrated, to transcribe with `youtube-transcriber`; check the captions first):**
full male body in Blender, parts 1–3 (`WhfTNvfOWUU`, `mvQzvKIiArs`, `-yHWdeh5B30`); full anatomy
(`fQtSXfBzAM8`); playlist by parts (`PLboXykqtm8dxTOQtZD7VvKHUCl9gUwuzQ`); dynamic male anatomy
(`d9p9ITltrH4`); upper chest (`bgWUezYtFsk`); Egyptian canon (`vuAFkV86tSs`, `Xttp5S0csns`); planes of the head
(`j8Qx_MDwkpw`, `nZx_xUDuWgc`); 3 ways to start a portrait (`QXQiji6fgjg`); posing MPFB (`U8yJInR5dS8`). Colossal
bust of Ramesses II (CG Cookie, livestream). Proko (anatomy for artists) has the free cuts on YouTube.

**Downloaded (2026-12-13, outside git, `ORIGEM.md` versioned):**
- `assets/external/human_base_meshes/`: Human Base Meshes v1.4.1 (CC0, 382 meshes): `GEO-body_male_realistic`
  (1.69 m, 10.6k faces), `GEO-head_sculpting_realistic`, `Head - Planar` / `Skull - Planar` (planes of the face, a
  base for a stone face), `Hand  - Realistic`, `Foot - Realistic`, primitive bodies by mass, skeleton.
- `assets/external/z_anatomy/`: Z-Anatomy (CC BY-SA 4.0, 307 MB): 894 individual muscles, 2218 bones, muscle
  insertions. It is an app template: open the `.blend` with `--factory-startup --disable-autoexec`, do not run the
  package's `.py` files.

**Meshes and scans (download only with ORIGEM.md; CC0 can go into git):**

| Item | License | Gap |
|---|---|---|
| Blender Studio *Human Base Meshes* (blender.org/download/demo-files, ~49 MB, no account) | CC0 | Face, hands and feet with clean topology; Shrinkwrap target |
| Z-Anatomy / BodyParts3D (GitHub, `.blend`, no account) | CC BY-SA (keep in `assets/external/`) | Individual muscles as geometry, to form the volume of the arm/chest |
| Bronze Osiris from the Mia (Sketchfab `s/6BtHy`; copy on Zenodo 10241168 to be confirmed) | CC0 | Atef crown, beard, staff, wrapped body |
| Bronze Horus falcon, Hunt Museum (Sketchfab) | CC0 | Real falcon head |
| Colossal Ramesses II, British Museum (Sketchfab, danielpett) | CC0 | Colossal pharaoh face, nemes, stone planes |
| Granodiorite Horus falcon, British Museum (Sketchfab) | CC BY (check) | Falcon in stone |

Sketchfab asks for a free login (the user downloads). SMPL-X (registration, non-commercial), CharMorph and MB-Lab
(GPL/AGPL) only duplicate MPFB. Threedscans (CC0) has no Egyptian pieces: it serves as a reference for a heroic
Greco-Roman body.

**Statue face from the planar head:** `tools/blender_face.py` (see `docs/en/pipeline.md`). Learned on Osiris: Multires
level 4 is enough (planes intact, 40 s); the MPFB body's neck sits in front of a lower chin (drop `neck_01` as well as
`head`); a `.blend` in `assets/external/` without `.gdignore` stalls Godot's `--import` (it tries to open the `.blend` and
stops without writing the new glb `.import` files); in `bx_sculpt`, `smooth` is its own method, not a `dab` brush.

**Relief as geometry without a window:** densify (Subdivision/Remesh) → Displace with the height texture, limited by
vertex group, and apply (apply scale first: Displace ignores unapplied scale); or sculpt with
`bx_sculpt`. Avoid baking directly from Multires (known faulty results; displacement comes out flat 0.5 without "Low
Resolution Mesh" and level 0).
