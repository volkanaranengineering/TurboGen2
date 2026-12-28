# 3D models, pictures and videos

TG200 at Design Revision 4.2, TG400 at Design Revision 3. First-pass concept, not checked by a qualified engineer and not for manufacture.

| Folder | Content |
|---|---|
| `models/` | Generated model source in Partdown text, one folder per model: complete machine and cutaway for each engine. `main.asm.txt` is the assembly, each `*.part.txt` is one part. |
| `pictures-r4.2/` | TG200 four-view pictures; `report-stills/` has 15 pictures of the systems and the new parts |
| `pictures-r3-inlet/` | TG400 (and older TG200) pictures at Revision 3 |
| `video/` | `TG200-tanitim-r4.2-tr.mp4` (walkthrough, 215 s) and `TG200-imalat-montaj-r4.2-tr.mp4` (manufacturing and assembly, 224 s), 1920 x 1080, Turkish text and subtitles, with their scripts. The narration is computer-generated with Supertonic 3 (OpenRAIL-M licence) |
| `video/*.srt` | Turkish subtitles, also inside the videos and off by default |
| `scripts-r4.2/`, `scripts-r3/` | Generators and checks for TG200 and TG400 |
| `review-r4.2/`, `review-r4/`, `review-r3/` | Geometry check results, part masses and as-drawn data |

## Regenerate the model source

Python 3, standard library only. TG200, from `scripts-r4.2/`:

    python3 routes_r3.py ../../turbogen2-design-r4.2/TG200-systems-r4.2.json 1 s200r4.json
    python3 generate.py tg200.json OUT --name TG200 --systems s200r4.json --closed

TG400, from `scripts-r3/`:

    python3 routes_r3.py ../../turbogen2-design-r3-systems/TG400-systems-r3.json 1.41421356 s400.json
    python3 generate.py tg400.json OUT --name TG400 --scale 1.41421356 --systems s400.json --closed

Leave out `--closed` for the cutaway. The result is Partdown text for the 3D Builds artifact type on claude.ai. There is no STEP file yet. The shell scripts (`r4.sh`, `all.sh`, `b.sh`, `enc7.sh`, `q7.sh`), `go.mjs`, the `voice/` scripts, `masses.py` and the check scripts keep the paths of the machine they ran on and need a Partdown builder, which is not part of this repository.

## Placeholders, not design data

Slot shape, blade shapes, fir-tree outline, coupling detail, seal land rings, liner holes, bolt sizes not given in the design files, rectifier, controller and brackets, ignition lead and harness routes. The turbine blade ring and the thicker compressor case are sized by an energy estimate only and are not proven burst containment. In the videos, flows, flame, rotor speed, tools and times are drawn for illustration. No manufacturer has reviewed the assembly sequence.
