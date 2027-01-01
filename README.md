# Arena Studio FPS

A browser arena built from the supplied Mixamo Studio HTML. Drop files into the folders below, commit them to `main`, and GitHub Actions will publish the updated game to GitHub Pages. The in-game **Assets & Mixamo** drawer also accepts temporary local model and texture imports.

## Model showroom

The game opens in the showroom with no enemies. Choose a model from the top bar, drag the canvas to rotate it, and scroll to zoom. Use **Auto rotate** or **Reset view** as needed. **Enter combat** starts a match. The **Showroom** button in the match returns you to the preview and clears enemies.

Use **Preview NPC** to inspect the loaded character and its animation clips without starting a match. Choose a clip in the lower toolbar and use **Pause** or **Play** to inspect the pose. Press **Preview NPC** again to return to the model library. Clips added through the asset drawer also appear in the preview.

The animation position slider scrubs a clip and pauses playback. The mannequin includes 12 original fall variations in `assets/models/animations/death_variations/`, alongside the original death placeholder. The game randomly chooses a named death clip and avoids immediate repeats when alternatives exist. Turn off **Randomize named death clips** in **Assets → Enemy** to use the selected Death Clip alone. Dead characters remain until the clip finishes and briefly hold the final pose.

For local Mixamo additions, append the retargeted GLBs through the Enemy drawer. Names containing `Death` or `Dying` join the random pool. Some clips start crouched or prone, so inspect them in the preview before using them with standing NPCs.

## Starter assets and scale references

The asset folders contain a skinned Mixamo style mannequin, matching animation clips, 21 game models, grid and panel textures, UI graphics, sound effects and music. Replace the placeholders with your own files as you go.

See the [scale and direction guide](reference/README.md) for the Blender source, FBX rig, meter references, origin placement and facing directions. Characters face glTF +Z; the first person camera looks along −Z.

## Asset folders

| Folder | Accepted files | How it is used |
| --- | --- | --- |
| `assets/models/characters/` | .glb | Optional humanoid fallback for the arena enemies when the NPC folder is empty. |
| `assets/models/npcs/` | .glb | Enemy character template. Takes priority over characters. |
| `assets/models/weapons/` | .glb | First person visual model; adjust its position and scale in the drawer. |
| `assets/models/animations/` | .glb | Additional rigged animation clips for the NPC. All files are loaded. |
| `assets/textures/floor/` | .png, .jpg, .jpeg, .webp | Repeating floor color texture. |
| `assets/textures/walls/` | .png, .jpg, .jpeg, .webp | Repeating wall and cover color texture. |
| `assets/textures/sky/` | .png, .jpg, .jpeg, .webp | Scene background panorama. |
| `assets/graphics/logos/` | .png, .jpg, .jpeg, .webp, .svg | Logo on the start screen. |
| `assets/ui/visuals/crosshair/` | .png, .webp, .svg | Replaces the center crosshair. |
| `assets/ui/visuals/hud/` | .png, .webp, .svg | Small graphic in the HUD. |
| `assets/audio/sfx/fire/` | .mp3, .wav, .ogg, .m4a | Shot sound. |
| `assets/audio/sfx/reload/` | .mp3, .wav, .ogg, .m4a | Reload cue. |
| `assets/audio/sfx/footsteps/` | .mp3, .wav, .ogg, .m4a | Randomly selected footstep or landing sound. |
| `assets/audio/music/` | .mp3, .wav, .ogg, .m4a | Looping background track during play, with a music toggle. |
| `assets/ui/audio/` | .mp3, .wav, .ogg, .m4a | Button click sound. |

For slots with one active asset, the first supported file in alphabetical order is used. Weapon models can be selected in the asset drawer. Fire, reload, footsteps and UI audio randomly choose from their folder. Empty folders retain the built-in visuals or procedural sounds where available. Subfolders are indexed too.

## Select a game model

Open **Assets & Mixamo**, choose the weapon tab, and select a model from **Model library**. The selection is saved in the browser. Open the numbered preview in the drawer to match names to shapes. Each model faces glTF −Z, has +Y up, and has its origin at the center of its bounds.

The game sets an initial camera offset using the model's length. Adjust the alignment sliders for your preferred view. **Reset** restores the selected model's starting offset. The models are static and use the game's procedural view motion.

## Preparing files

### Models and animation

- Export a self-contained **GLB** with textures embedded. FBX, OBJ, Blender files and separate glTF buffers are not indexed. Keep source files outside the asset folders.
- For Mixamo, download a character with skin and export or convert it to GLB. Export extra clips using the same skeleton and bone names. The runtime does not retarget different rigs.
- Use descriptive clip names such as `Idle`, `Run`, `Attack` and `Death`. Matching names are assigned automatically; choose clips in the drawer if needed. Export clips in place when you want the game to control movement.
- For the first person visual, use a sensible origin and scale. Open the drawer to adjust scale, X/Y/Z and rotation. Embed materials and textures in the GLB.

### Retarget a local Mixamo FBX

The repository includes a Blender script for retargeting an animation to the reference mannequin. Keep downloaded source files and generated clips in a local folder until you have checked their distribution terms.

Run from the repository root with Blender installed.

```sh
blender -b --factory-startup -t 2 --python-exit-code 1 \
  --python scripts/retarget_mixamo.py -- \
  --source /path/to/Idle.fbx --output /path/to/Idle.glb --name Idle --in-place
python3 scripts/check_animation_glb.py /path/to/Idle.glb
```

The script uses the reference rig in `reference/mixamo/` and refuses to overwrite an existing output. The optional `--in-place` flag removes horizontal hip translation. The vertical motion is retained. The rotation transfer assumes the source and reference face the same direction in their rest poses.

Open **Assets → Enemy → Append Mixamo Animation GLBs** to load local clips for the current session. Return to the showroom and select **Preview NPC** to inspect them. For a persistent local installation, put the GLBs in `assets/models/animations/` and run `python3 scripts/build_assets.py`. Remove or rename the original placeholders if you want automatic mapping to prefer your replacements. Verify the state mapping in the Enemy drawer.

### Images and UI

- Use seamless square images for floor and wall textures. Start at 1024 × 1024 or 2048 × 2048 and adjust tiling in the drawer.
- Use a 2:1 equirectangular image for the sky panorama.
- Use transparent PNG or WebP for logos and HUD graphics, and a square transparent crosshair with clear edges. SVG is supported for UI and logos.
- These texture slots use color images. Separate normal, roughness and metallic maps are not applied automatically; embed model materials in the GLB.

### Audio

- Use short, trimmed clips for effects and clicks; leave enough headroom to avoid clipping. Several variations work well for footsteps.
- Use a seamless loop for music. MP3 is a convenient general choice; WAV files can be large. Browser codec support varies, especially for OGG and M4A.
- Audio begins after a user interaction. Music pauses while the asset drawer is open and can be muted with the HUD toggle.

## Add assets on GitHub

1. Open the repository and navigate to the appropriate folder.
2. Choose **Add file → Upload files**, select your files, and commit to `main` (or merge a pull request into `main`).
3. Open **Actions → Publish Arena Studio** to see the deployment. Once it completes, open the Pages URL shown in the deployment.
4. Refresh the game. Rename or remove earlier files if you want a different first alphabetical choice.

Only upload assets you have permission to use and distribute. Keep files reasonably small for browser loading and GitHub storage. The repository is public to support the hosted demo; anything committed is public.

## Run locally

From the repository root, rebuild the index and start a local server:

```sh
python3 scripts/build_assets.py
python3 -m http.server 8000
```

Open [http://localhost:8000](http://localhost:8000). Run the index command again after adding or removing files. The build workflow generates its own index for Pages, so you do not need to commit a regenerated manifest for hosting. Internet access is required for the existing Three.js, Tailwind and font CDN dependencies.

## Play and edit

- Select **Play / Resume**. Desktop: WASD to move, mouse to look, Shift to sprint, C to crouch, Space to jump, left click to fire, right click to aim, R to reload, and Tab to open the drawer. Mobile uses the on-screen controls.
- In the drawer, import a local model or texture to preview it without committing. These imports last for the current page session.
- Adjust the character, animation mapping, weapon view and texture tiling in the drawer. Export the JSON settings to keep a copy and import it later. Settings do not change the repository automatically.
- If a model does not appear, check that it is a self-contained GLB and inspect the browser console. If a clip does not move the character, check the skeleton and clip mapping.

## Project files

- `index.html`: arena, interface and live import controls.
- `asset-pack.js`: loads indexed repository assets and manages optional audio and UI graphics.
- `scripts/build_assets.py`: creates the asset index from the folders.
- `.github/workflows/pages.yml`: builds and publishes the site on pushes to `main`.

To regenerate the original fall variations into a new folder, run

```sh
blender -b --factory-startup -t 2 --python-exit-code 1 \
  --python scripts/build_death_variations.py -- \
  --output-dir /path/to/new/death_variations
node --test scripts/test_death_variations.mjs
```

The generator refuses to overwrite existing files. Copy the generated GLBs into the animation folder and rebuild the asset index to use them locally.
