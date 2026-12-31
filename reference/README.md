# Scale, origin and Mixamo references

![Scale and direction diagram](Scale_and_Directions.svg)

## Coordinate convention

| Item | Reference |
| --- | --- |
| Units | 1 glTF / Three.js unit = 1 meter |
| Up | +Y in glTF; +Z in Blender |
| Character front | +Z in glTF; −Y in Blender |
| Camera forward | −Z in glTF; +Y in Blender for the viewmodel block |
| Character origin | Ground between the feet, at (0, 0, 0) |
| Viewmodel origin | Center of the block; the game applies camera space offsets |
| Axes colors | Red = X, green = Y, blue = Z in the exported GLB |

The arena rotates NPC roots toward the player using +Z as their forward direction. If a model faces backward, rotate it 180° around glTF Y before exporting, or use the drawer's enemy yaw setting. Blender's viewport axes differ from glTF: use the exporter’s normal Y-up conversion.

## Files

- `scale/One_Meter_Cube.glb`: 1 × 1 × 1 m, with its base at the origin.
- `scale/Two_Meter_Ruler.glb`: 2 m tall, with 20 cm ticks.
- `scale/Origin_Axes.glb`: colored axes starting at the origin; blue points toward +Z.
- `mixamo/Mannequin_T_Pose.fbx`: skinned 1.80 m mannequin and named skeleton in a neutral T pose.
- `mixamo/animations/`: matching FBX skeleton animation clips for importing onto the reference rig.
- `mixamo/Mannequin_Rig_and_Actions.blend`: editable Blender rig, mesh and original placeholder actions.
- `../assets/models/npcs/01-mannequin-mixamo.glb`: game-ready skinned mannequin.
- `../assets/models/animations/`: matching clips for Idle, Run, Attack, Death, Walk, Jump and Crouch.
- `../assets/models/weapons/01-viewmodel-size-block.glb`: abstract 0.50 × 0.12 × 0.12 m viewmodel block with Idle, Fire and Reload clips.

The mannequin uses a Mixamo style hierarchy and names such as `mixamorig:Hips`, with left and right limbs and finger chains. Its segmented mesh uses rigid weights to make the pivot locations easy to see. These are original placeholder actions, not animations downloaded from Mixamo. A third party service may still require manual mapping; acceptance by Mixamo has not been confirmed.

## Use in Blender

1. Open the `.blend` file to edit the skeleton, mesh or actions. In the Action Editor, choose an action from the action selector.
2. To compare another model, import the scale cube or ruler with **File → Import → glTF 2.0**. Import the axes at the same origin to see the forward direction.
3. Put a character's feet on the ground plane and align its face with the blue +Z arrow in glTF space. In Blender this is −Y. Apply object scale before exporting.
4. Export a self contained GLB with skin and animations enabled. Keep the same bone hierarchy and names when reusing the clips. Check the exported pose and scale in your editor.
5. For the viewmodel, import the size block as a reference. Its amber end points along glTF −Z. Center your replacement on its origin, then adjust the viewmodel offsets in the game drawer.

## Use in the arena

The NPC, animation clips, viewmodel, textures, UI graphics, effects and music are already in the indexed asset folders. Replace or rename these files to use your own assets. Single asset slots select the first file alphabetically; remove the placeholder or give your replacement an earlier name.

The arena maps Idle, Run, Attack and Death automatically. Walk, Jump and Crouch are extra references available in the animation selectors; the current game has no separate state for those clips. Viewmodel GLBs can contain named Idle, Fire and Reload clips. Clips must share the mannequin's rig to play correctly; the game does not retarget skeletons.

For a local preview, run `python3 scripts/build_assets.py` and serve the project over HTTP. For GitHub Pages, commit changes to `main`; the workflow indexes the assets automatically.

## Regenerate the placeholders

The repository includes the source scripts. With Blender installed, run these from the repository root in this order:

```sh
blender -b --factory-startup -P scripts/build_reference_models.py
blender -b --factory-startup -P scripts/build_viewmodel_clips.py
python3 scripts/build_placeholder_images.py
python3 scripts/build_assets.py
```

The audio files are original generated placeholders. The music file has short edge fades for looping. Effects are separate WAV files; music is an MP3. Replace them with your own licensed audio as needed.
