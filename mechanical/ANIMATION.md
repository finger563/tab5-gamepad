# Tab5 assembly films

The [assembly guide](https://finger563.github.io/tab5-gamepad/#videos) includes two 24 fps videos with numbered steps and direct links to their editable Blender projects. Scrub between named timeline markers in Blender. Each moving part group has a parent empty. The cable has a shape key for the last part of the slide.

* **System assembly** starts with the five populated boards. It shows shoulder installation, the controller carrier, both decks from underneath, the two JP1 settings, an exploded close-up of each A6 rear component type with orientation dots, bypass capacitors and bus resistors, connecting both five-pin buses and local shoulder plugs and routing the five-wire link, closing the grips, the lower rail and docking.
* **Docking** starts with both rails attached to an empty controller. Press both latch buttons and slide off the top rail, connect the tablet end of the cable while powered off, lower the tablet, slide it into the bottom channel, secure the top rail and connect the grip end last.

Use the [assembly notes](../ASSEMBLY.md) for soldering, the harness map and bench checks. The battery is already fitted. The rear placement sequence isolates the six SMT parts for clarity. Fit these before the through-hole controls on the real boards. Internal wiring, screw engagement and the flexible cable are simplified. The model does not simulate strain, torque, hand clearance or actual loads. The display is a mockup.

A5.5 adds the spring seats, cup-down buttons, keyed dovetail blocks and their permanent fasteners after deck closure. The docking film shows the buttons dropping, the rail sliding clear, the ramps compressing the springs on return and both noses rising. Check both catches before lifting. The springs use separate free and compressed shapes.

The assembly film shows the carrier sliding into place from the heel, the Grip PCBs on six pins and the nine ledges in each shell. It also shows both shoulder boards sliding into guides. Close-ups show the bottom stops and the retaining tabs underneath each deck. The assembly film also shows the three M2 × 4 carrier screws going in before the pre-crimped PH leads, the short return loop and the taped lower saddles. The installation check also tests the five evaluated cable meshes against the rail, both tubs and one another while South slides into place. Shape keys illustrate the sequence. They do not conserve cable length.

The [route data](paths.json) contains pairs of world positions and cubic handle offsets in mm. B and C describe the two ends of the cross-grip bus. L describes the short bus, S the left shoulder and R the right. Suffixes count from zero in pin order. The generator joins the long leads with straight spans and adds axial exit segments. The [clearance script](clearance.py) checks the nominal Blender curves directly. The short, long and inset cases substitute the interior control points from paths-short.json, paths-long.json and paths-inset.json, keeping the same terminals. Each case checks the resulting lengths, bend radii and separations.

## Build the editable projects

From the repo root, use Blender 5.3 with the current mechanical/Tab5.blend.

```sh
blender -b mechanical/Tab5.blend --python-exit-code 1 -P mechanical/animate.py -- assembly check save
blender -b mechanical/Tab5.blend --python-exit-code 1 -P mechanical/animate.py -- docking check save
```

This writes build/assembly.blend and build/docking.blend plus a shots.json in each matching subfolder. Run `python mechanical/latch_check.py` in the bpy environment after generating the gauges for the independent 0.1 mm rail sweep and spring calculations. The animation check compares evaluated mesh surfaces at each frame of the channel, tablet and USB movements. It checks the pack, tablet, rail, shell, power and lock controls, USB adapter bodies and ribbon. It excludes the tablet's own contacts and ribbon terminations. It cannot certify fit between frames or prove manufacturing clearance.

## Render and encode

Use Python with Pillow and imageio-ffmpeg 0.6.0 installed. The title layer uses Segoe UI or DejaVu Sans. Add the optional argument gpu after render on an OptiX machine. Append `steps 7 11` to render only steps 7 through 11 of an existing sequence. Use preview in place of render for small stills at the start, middle and end of each shot.

```sh
blender -b mechanical/Tab5.blend --python-exit-code 1 -P mechanical/animate.py -- assembly render
blender -b mechanical/Tab5.blend --python-exit-code 1 -P mechanical/animate.py -- docking render
python mechanical/encode.py assembly
python mechanical/encode.py docking
```

The encoder places transparent 1600 × 900 frames on a 1920 × 1080 canvas, adds instructions and holds each final pose for 16 frames. The chapter files use the encoded timing. To reuse the nine common shots after rendering the entire assembly, use docking render intro with Blender and docking reuse with the encoder.

CI rebuilds and checks both editable projects. It checks the chapter labels against the Blender timeline and publishes the committed MP4 and WebVTT files with them. Regenerate the videos when the model, instructions or choreography change.
