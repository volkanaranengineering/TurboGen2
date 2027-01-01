# TG200 five minute operation video (Turkish), Design Revision 4.2

- `TG200-calistirma-r4.2-tr.mp4`: 5 min 40 s, 1920 x 1080, 30 pictures per second, spoken Turkish narration (Supertonic 3, voice 6), Turkish subtitles inside (off by default) and as `.srt`. The engine clock runs in real time from 0:00 to 5:00 after a 16 s introduction.
- `run-5min.csv`: every value behind the gauges, each 0.1 s.
- Conditions: sea level, 15 C, new engine, no fan or flight speed effects.

## Where the numbers come from
| Part of the run | Source |
|---|---|
| Speed above about 39,000 rpm, all loads 0 to 200 kW (1:02 to 4:30) | Project cycle model of Revision 4.2 (same as `performance_r4_2.py`: 102.7 kg/h and 733 C at 200 kW, 75.9 kg/h at 100 kW), solved 50 times a second with the rotor inertia 0.0527 kg m2. Half the time step changes speed by at most 4 rpm and temperature by 0.4 C |
| Start, idle and speed changes below 39,000 rpm | ESTIMATE. The component maps do not reach down there; they are extended by similarity rules marked ASSUMED in `sim.py`. Below about 27% speed the assumed start curve of the project is used. Starter: 12 N m, at most 15 kW, off between 50 and 55% speed, as in the systems data |

Turbine inlet temperature is the mean gas temperature at the burner exit, without hot streaks (up to about 146 C above the mean at the worst rated point).

## Chosen for this video, not design decisions
Idle 33,000 rpm, load profile, load steps in 0.5 to 1 s, controller gains, igniters on from 0:06 to 0:16, brake resistor from 100.5% of the set speed, cool-down at idle. Idle speed is still open in the design.

## Drawn for illustration
Flow marks, flame, glow, power marks, slowed rotor.

## Rebuild
All scripts except `sim.py` and `base4.py` keep the paths of the machine they ran on.

`sim.py` (needs the solver and the r3-core, r3-systems and r4.2 folders, see `base4.py`), `mkdata.py`, `takes.py`, `mix.py`, then `esbuild op.js --bundle --format=iife --outfile=bundle.js`, `q.sh` (about 50 minutes with 4 workers) and ffmpeg as in `../turbogen2-cad/video/scripts-r4.2-tr/enc7.sh`. `op.js` reads the cutaway mesh made from `../turbogen2-cad/scripts-r4.2/` with the 3D Builds command `model.export` (`.json`).
