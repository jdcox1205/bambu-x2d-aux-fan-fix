# Bambu Lab X2D: make the aux fans follow your filament setting

On the X2D, the filament profile's **Auxiliary part cooling fan** setting is ignored.
After the first layer the aux fans run between 70% and 100% for PLA, whatever you set. These
printer presets fix that, so the aux fan speed in your filament profile is the speed the
printer uses.

Discussion: [X2D – Managing the Aux fan speeds](https://forum.bambulab.com/t/x2d-managing-the-aux-fan-speeds/250877)
on the Bambu Lab forum. The fix is the one described there by BossBaby; this repo packages
it as presets you can import.

## The cause

For the first layer, the X2D's **Layer change G-code** sets the aux fans to your filament's
**Initial layer fan** speed. On the layer after that, it hands the fans over to the
printer's chamber autocooling with one `M142 P1` command, and the printer keeps those
limits for the rest of the print. **Change filament G-code** sends the same command again
after every filament change:

```gcode
M142 P1 R30 S40 U{max_additional_fan/100.0} V1.0 O45 ; set PLA/TPU ND0.4 chamber autocooling
```

`U` is the lowest the aux fans may run and `V` the highest. `V` is hardcoded (1.0 = 100%
for PLA/TPU, 0.5 = 50% for PETG), and `U` doesn't come from your filament's aux fan
setting either. Slicing the same PLA project with the aux fan at 0% and at 70% gives
identical G-code: `U0.7 V1.0` in every `M142 P1` line. On the printer that showed as the
aux fans sitting at 70% (with the chamber cool, the printer stayed at the low limit).

## The fix

Every `M142 P1` line is changed to use the filament's aux fan setting for both values:

```gcode
M142 P1 R30 S40 U{additional_cooling_fan_speed[current_filament_id]/100.0} V{additional_cooling_fan_speed[current_filament_id]/100.0} O45
```

In **Change filament G-code** it uses `next_filament_id`. Nothing else is changed. The
presets inherit everything else from Bambu's stock X2D presets, and the exhaust fan line
(`M142 P6`) is left alone, so the chamber still vents if it gets warm.

## Install

1. Download the preset for your nozzle size from [`presets/`](presets/).
2. In Bambu Studio, **switch to the Prepare tab** (the import reports "0 configs imported"
   from other tabs), then **File → Import → Import Configs** and pick the file.
3. In the printer dropdown, select **"Bambu Lab X2D 0.4 nozzle - aux fan follows filament"**
   (or your size) under **User presets**. Check the plate type: it may switch to
   Engineering Plate the first time.

   <img src="images/printer-preset-menu.png" alt="Printer dropdown with the imported preset under User presets" width="500">

   Each preset is tied to one nozzle size. Changing the **Diameter** dropdown switches back
   to Bambu's stock "Bambu Lab X2D" preset, so import the preset for each nozzle size you
   use and select it again after changing nozzles.
4. In your filament profile, open **Cooling → Auxiliary part cooling fan** and set
   **Linear ramp up → ramp up to** to the speed you want. That number is the one the
   printer now uses. **Initial layer fan** sets the first layer.

   <img src="images/filament-aux-fan-setting.png" alt="Filament settings, Cooling tab: Auxiliary part cooling fan, ramp up to 30%" width="600">

For PETG, Bambu's own X2D PETG profiles already ask for 0%; with this preset the printer
now follows that.

## Check that it works

- **On the printer:** after the first layer or two, the Left (Aux) and Right (Aux) fans
  should show your filament's setting. Tested on an X2D with a 0.4 nozzle, Bambu PLA Basic
  with the aux fan set to 30%:

  | Stock X2D preset | This preset |
  |---|---|
  | <img src="images/before-stock-preset-70.png" alt="Stock preset: Left and Right aux fans at 70%" width="380"> | <img src="images/after-fixed-preset-30.png" alt="Fixed preset: Left and Right aux fans at 30%" width="380"> |
  | Aux fans at **70%**, ignoring the 30% setting | Aux fans at **30%**, as set |

- **In the G-code:** slice, export the plate's G-code, and search for `M142 P1`. The `U`
  and `V` values should equal your setting (30% → `U0.3 V0.3`).

## Notes and limits

- The first layer is unchanged: the aux fans run at the filament's first-layer aux fan
  speed (40% by default), and at 100% while the printer heats up.
- `M142` isn't documented by Bambu; what `U`/`V` do was worked out by forum users. Some
  users report the printer occasionally raising the fans on its own anyway.
- With the aux fans lower, the closed chamber runs warmer. For PLA keep some airflow
  (20–30%) rather than 0% to avoid heat creep and clogs.
- Built from Bambu Studio 02.09.02.65 (profiles 02.09.00.89). Only the 0.4 preset has
  been tested on a printer. The 0.2, 0.6 and 0.8 presets use the same G-code and inherit
  from Bambu's matching nozzle presets.

## Rebuilding after a Bambu Studio update

Bambu may change these templates. `make_presets.py` rebuilds the presets from your
installed Bambu Studio and stops with an error if the templates no longer look as
expected:

```sh
python3 make_presets.py                      # macOS or Windows default install
python3 make_presets.py --profiles "PATH/TO/Bambu Studio/resources/profiles"
```

It needs Python 3.8 or later and nothing else.

## License

The G-code in the presets comes from [Bambu Studio](https://github.com/bambulab/BambuStudio),
which is licensed under AGPL-3.0, so this repository is too. See [LICENSE](LICENSE).
Not affiliated with Bambu Lab. Use at your own risk.
