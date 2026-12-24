# Art brief: hex-defense, first playable
High fantasy tower defense on hexagonal terrain. Look: heroic stylized 3D; chunky, clean, big readable shapes; soft bevels; rich colour; no textures. It must look slick and impressive, and read instantly from a strategy camera (pitch ~50 deg, any side, a hexagon about 90-130 px wide on a 1280-1920 px screen).
Targets to match (LOOK at them first): `concept/round3/build.jpg` (the valley this level recreates), `concept/round3/hud_build.jpg`, `concept/round2/kingdom_towers.jpg`, `concept/round2/kingdom_foes.jpg`, `concept/round3/commanders.jpg`, `concept/round3/evil.jpg`.

The bar (from the owner): one idea per tower, one hero shape owning the hexagon; no scattered little props; no random collections of buildings; blows visibly land; nothing modern; calm ground; attention to detail. Detail means crafted shapes (stone courses, trims, roof tiles, rivets, folds, faces), not noise.

## Rules
- Use `art/kit.py` for everything (read it all first). Write your own `art/<your>.py` build script, run with `python art/build.py <script> --only=...` (background Blender, no windows ever, never touch the user's running Blender/Godot). You may add helpers in your own script; do not edit kit.py (tell me if it has a bug).
- Every asset: reset() -> build -> clips -> shade_all() -> shot()s -> export(). Put each in a function, with a dict name -> function and `--only`.
- Blender +Y = FRONT. Stand on z=0, centred. Hexagon corner radius 1 (corners on +-X, flat edge toward +-Y at 0.866). LEVEL = 0.7.
- Few objects: join everything static into one mesh; separate objects only for moving parts. Materials only vc, metal, glow_*.
- Faces must face outward (backfaces are culled). Glow faces sit slightly proud of the wall.
- LOOK at your renders (Read the PNG; join with --sheet to save time), be a harsh critic, and improve at least twice: silhouette, proportions, colour separation, charm. Check at small size too: what does it read as at 100 px?
- Icons: `icon("icon_<name>", ...)` = 256 px transparent PNG, subject filling ~90% of the frame.
- Commit your work on your branch (scripts, .glb, icons; not art/shots). Do not merge. Report: names built, triangle counts, clip names and lengths, anything the game must know, and what you think is weakest.
