# Scripted vehicle ideas for RoadCraft: a road sweeper, a sand loader and a crew bus

![Road sweeper on the test map, with sand piles and the crew bus behind it](media/sweeper_and_bus.webp)

Example scripts for three vehicle ideas, tested in the RoadCraft Mod Editor:

1. **Road sweeper** with a front brush that clears loose stones and dumped sand.
2. **Sand loader**: the game's Kronenwerk L-34 dozer with a bucket that scoops sand, carries it and loads dump trucks.
3. **PAZ crew bus**, just for fun: a bus full of workers that can also recall other vehicles.

Videos: [sweeper and crew bus](https://www.youtube.com/watch?v=xxy2LvDKIyQ), [sand loader](https://www.youtube.com/watch?v=ElTZO3z0SLc)

The scripts are examples to show how the idea plays. They are not meant as finished game code.

| Folder | Vehicle |
|---|---|
| `azov-sweeper-rs100x` | Azov Road Sweeper RS-100X |
| `kronenwerk-loader-sl000x` | Kronenwerk sand loader, on the game's own L-34 |
| `paz-bus-cb100x` | Crew Bus CB-100X |
| `film-camera` | Not a vehicle: a camera for smooth video shots in the Mod Editor |

`X` marks a version with scripts. Normal mods without scripts are published on saber.games.

## Why

Working with sand is one of the most satisfying things in RoadCraft. You dump it, spread it, flatten it, and a rough track slowly turns into a road. It is hard to stop at "good enough".

But sand only goes one way. Once it is on the ground, you can push it around, but you can't pick it up again or clean it off. Leftover piles and stones stay on finished asphalt.

These two vehicles close the loop:

- The **sand loader** scoops up leftover sand, carries it and loads it into a dump truck, so it can be used again.
- The **sweeper** clears the last sand and stones, so the road looks finished.

Dump, spread, scoop, reload, sweep: more to do with the sand that is already there, and a clean road at the end.

Mods can already push stones away with a brush. Moving sand like this needs scripts, and scripts can't be packed into a mod. So this part needs support from the game.

## Sand sweeper

[`azov-sweeper-rs100x/prop_azov_sand_sweeper.ssc`](azov-sweeper-rs100x/prop_azov_sand_sweeper.ssc)

| Mode | What it does |
|---|---|
| Off | Brush up, for driving |
| Stones | Brush down, throws loose stones to the right |
| Collect sand | Takes the sand under the brush and piles part of it up on the right |
| Sweep sand | Clears the road and leaves only a small row on the right |

- The player changes modes with the dozer's own previous/next controls and icon row.
- The brush lifts by itself in reverse and comes down again when driving forward.
- The sand sound gets louder with more sand under the brush.

How it works:

- `SweepSand()` checks seven points along the brush with `GetSandHeightAt`. Where there is sand, it removes it and puts a share on the right with `SpawnSandAt`.
- The share is `collectShare` (35 %) or `sweepShare` (15 %). The rest disappears, like dust and sand picked up by a real sweeper.
- Only the loose sand layer is touched. The script never digs into the ground or the asphalt.
- `LiftInReverse()` moves only the arm. The chosen mode stays on.

Known limits:

- Sand is removed with `DbgRemoveSand`, a debug function. A proper game function would be needed.
- The mode names, hint text and icons are borrowed from the dozer or written directly in the script, in English only.
- Multiplayer was not tested.
- `testRun` and the measuring functions are only for testing.

The script expects a truck that already has these parts: a mulcher/stump grinder with a rotator named `Mulcher`, the grader controller, the action mapper, and an arm constraint named `frame_control` with the states `idle` and `enabled`.
The brush sounds are set in the truck's settings: `addon_grader_dig_sand_start` and `addon_grader_dig_sand_stop`.

## Sand loader

![The L-34 with a bucket pours sand into a dump truck](media/loader_and_dump_truck.webp)

[`kronenwerk-loader-sl000x/prop_l34_sand_bucket.ssc`](kronenwerk-loader-sl000x/prop_l34_sand_bucket.ssc) | Video: https://www.youtube.com/watch?v=ElTZO3z0SLc

The game's dozers push and flatten sand, but cannot pick it up. This script gives the L-34 a bucket, so leftover sand can be picked up and used again.

| Action | What happens |
|---|---|
| Lift or turn the bucket up in sand | It takes the sand at its edge until it is full (4.5 m³) |
| Turn the bucket down | The sand slides out by its own weight, more the steeper the bucket stands |
| Pour above a dump truck | The sand goes into the truck; no button needed. A full truck stops it and the rest stays in the bucket |
| Drive forward with the bucket low | Pushes low sand along in front of it |

- The arm and the bucket use the game's own dozer controls. Keys 3 and 4 also turn the bucket: 3 tips it, 4 rolls it back. On a controller it is D-pad up and down while L1 or R1 is held. `isRotateSwapped = false` swaps them.
- The slider for the blade's sideways tilt is taken off the screen, because the bucket does not use it.
- 4.5 m³ is more than the bucket would really hold. It is meant for gameplay: two loads fill the Tayga dump truck (8.9 m³).

How it works:

- `ScoopSand()` measures the sand around the edge before and after each step and adds only the difference to the load, so sand does not appear from nothing (within about 1 % in the tests).
- `HeldNow()` says how much sand can lie in the bucket at its angle. What is above that slides out in `PourSand()`.
- `FindBed()` and `CheckBed()` look for a dump truck's load space under the edge. `PourIntoBed()` then raises the truck's own load, so the truck shows the sand and can tip it out as usual.
- `ShowSand()` lets the sand in the bucket slide along the floor to the edge while the bucket tips. A full bucket has a round mound that is flat from half full. `ShowLumps()` drops loose lumps over the edge.
- `mountUp` and `mountBack` set where the bucket hangs on the dozer's plate.
- The bucket and the sand in it are our own models, made by the Blender scripts in [`kronenwerk-loader-sl000x/model`](kronenwerk-loader-sl000x/model). The script hides the game's blade under the ground.

Known limits:

- Sand is removed with `DbgRemoveSand`, as in the sweeper.
- The bucket has no collision of its own, and the dozer does not feel the weight of the sand.
- Pouring into a truck was tested with the Tayga 6455B only, and not again since the bucket was mounted higher. Slopes, multiplayer and a real controller were not tested.
- The picture and the video show an earlier version of the bucket.
- `testRun`, `testTruck`, `testLowPile`, `testLook` and the measuring functions are only for testing.

## Crew bus

[`paz-bus-cb100x/prop_seated_workers.ssc`](paz-bus-cb100x/prop_seated_workers.ssc)

- Seats copies of the game's driver figure in rows inside a vehicle. The bus uses 8, one per bench.
- `liveMirrors` switches the live mirror pictures on for the test game.
- It also gives a test map some Service Tokens (`recallTokens`), because test maps start with none.
- Recalling vehicles needs no script. The bus uses the same settings as the game's own Field Service Vehicle.

Seat settings used for the bus:

```
prop_seated_workers   =   {
   rows   =   5
   seatsPerRow   =   4
   seatStep   =   0.44
   aisle   =   0.56
   skipSeats   =   2
   emptyRightRows   =   2
   liveMirrors   =   True
   leftSingleX   =   0.72
   rowStep   =   0.8
   firstRowZ   =   1.05
   seatHeight   =   1.5
   rightSingleX   =   0.66
   recallTokens   =   10
}
```

## Film camera

[`film-camera/film_camera.template.ssc`](film-camera/film_camera.template.ssc), [`film-camera/film_shots.py`](film-camera/film_shots.py)

Moves the game's own free camera along a planned path and saves one picture per step, without the display. The game runs slowed down while it does that, so the video is smooth however slow the PC is.

1. Write the shots into a file like [`example_shots.json`](film-camera/example_shots.json): where the vehicle stands, the camera's path in metres from the vehicle, what it looks at, and the seconds. A shot can also go around the vehicle in a circle.
2. `python film_shots.py example_shots.json --out <folder>` writes `prop_film_camera.ssc`. It also tells you if a shot cuts off a part of the vehicle.
3. Copy the four `prop_film_camera` files to `mods_source/ssl/film_camera/` and give the part `prop_film_camera` to one vehicle on the test map.
4. Start the test game. After 25 seconds it films all shots by itself. Put the pictures together with any video program.

Known limits:

- It writes many pictures, 30 for each second of video.
- Single pictures can come out damaged. Leave them out.
- Moving vehicles are filmed in slow motion of the game and were not tested yet, only parked ones.

## Trying it

This works only in the Mod Editor's test game, not in an uploaded mod.

1. Copy the script files to `mods_source/ssl/azov_script_test/`. The `.resource` files expect this folder name.
   The sand loader goes to `mods_source/ssl/l34_bucket/` instead, and its two models have to be built and imported first as `l34_bucket_mod` and `l34_bucket_sand_mod`.
2. Add the script's part to a test vehicle's generated `.cls` file, and its `.prop.resource` to the `linksDesc` list in the `.cls.resource` file.
3. In the Mod Editor's `editor.cfg`, set `UseBinarySsl: false` under `SSL: Loading:`, so it compiles scripts from source. The editor resets this at every start.
4. Start the map in Game mode.

The vehicle models are not included. The bucket can be built with the Blender scripts.

## Related mod

The released [Azov Road Sweeper](https://saber.games/games/roadcraft/mods/azov-road-sweeper) uses no scripts and clears stones only.

## About

Free fan-made project, not an official RoadCraft update. RoadCraft and its game code belong to their owners; no game files are included.
Made with help from Claude (AI).

## Use of the scripts

There is no open-source license here.

- RoadCraft, its script language and the game functions used here belong to their owners. This project claims no rights to them.
- Saber Interactive may use, change or rewrite the code written for this project in any way, free of charge and without credit.
- Everyone else is welcome to read it and learn from it.
