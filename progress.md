Original prompt: implement

## Model library

- Added the 21 exported GLBs and their numbered preview to the weapon asset folder.
- Added a model selector with browser persistence and a starting offset based on model length.
- Kept the scale block in the reference folder.

## Verification

- Loaded all 21 models in Chromium and confirmed selection persistence after reload.
- Reviewed the model library and first person views. Adjusted view lighting and
  texture color handling after reviewing the screenshots.
- The models are static visuals. Gameplay statistics remain shared.

## Showroom

- The game opens in an enemy-free showroom with model selection, orbit,
  zoom, reset and automatic rotation.
- Combat starts only from the showroom button. Returning clears enemies.
- Chromium verified the showroom controls, model switching, combat entry and
  return to the showroom.
