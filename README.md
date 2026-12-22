# Bambu Lab X2D: make the aux fans follow your filament setting

The X2D ignores the aux fan setting in the filament profile. After the first layer, the
aux fans run between 70% and 100% for PLA, whatever the setting says. These printer
presets make the printer use the aux fan setting.

BossBaby described this fix in the Bambu Lab forum thread
[X2D Managing the Aux fan speeds](https://forum.bambulab.com/t/x2d-managing-the-aux-fan-speeds/250877).
This repo packages it as presets you can import.

## The cause

On the first layer, the X2D's Layer change G-code sets the aux fans to the filament's
Initial layer fan speed. On the next layer, one `M142 P1` command switches the aux fans to
the printer's chamber autocooling. The printer keeps those limits for the rest of the
print. The Change filament G-code sends the same command again after every filament
change.

```gcode
M142 P1 R30 S40 U{max_additional_fan/100.0} V1.0 O45 ; set PLA/TPU ND0.4 chamber autocooling
```

`U` is the lowest speed the aux fans may run at, and `V` is the highest. Bambu hardcodes
`V`. It is 1.0, or 100%, for PLA and TPU, and 0.5, or 50%, for PETG. `U` does not come from
the aux fan setting either. I sliced the same PLA project with the aux fan setting at 0%
and at 70%, and both slices had `U0.7 V1.0` in every `M142 P1` line.

## The fix

The presets change every `M142 P1` line to use the aux fan setting for both limits:

```gcode
M142 P1 R30 S40 U{additional_cooling_fan_speed[current_filament_id]/100.0} V{additional_cooling_fan_speed[current_filament_id]/100.0} O45
```

The Change filament G-code uses `next_filament_id` in place of `current_filament_id`.
The presets change nothing else and inherit every other setting from Bambu's stock X2D
presets. The exhaust fan line, `M142 P6`, stays as it is, so the exhaust fan still cools
the chamber when it gets warm.

## Install

1. Download the preset for your nozzle size from [`presets/`](presets/).
2. In Bambu Studio, switch to the Prepare tab. From other tabs, the import reports
   "0 configs imported". Open the File menu, choose Import, then Import Configs, and pick
   the file.
3. In the printer dropdown, select "Bambu Lab X2D 0.4 nozzle - aux fan follows filament"
   under User presets. Pick the name with your nozzle size if it isn't 0.4. Check the plate
   type, because Bambu Studio may switch it to Engineering Plate the first time.

   <img src="images/printer-preset-menu.png" alt="Printer dropdown with the imported preset under User presets" width="500">

   Each preset works with one nozzle size. Changing the Diameter dropdown switches back to
   Bambu's stock "Bambu Lab X2D" preset. Import the preset for each nozzle size you use,
   and select it again after you change nozzles.
4. In your filament profile, open the Cooling tab. Under Auxiliary part cooling fan, set
   "ramp up to" to the speed you want. This is the aux fan setting, and the printer now
   uses it. Initial layer fan sets the speed for the first layer.

   <img src="images/filament-aux-fan-setting.png" alt="Filament settings, Cooling tab: Auxiliary part cooling fan, ramp up to 30%" width="600">

Bambu's own X2D PETG profiles set the aux fan to 0%. With these presets, the printer
follows that setting.

## Check that it works

- **On the printer.** After the first layer or two, the Left (Aux) and Right (Aux) fans
  show the aux fan setting. I tested an X2D with a 0.4 nozzle and Bambu PLA Basic, with
  the aux fan setting at 30%.

  | Stock X2D preset | Fixed preset |
  |---|---|
  | <img src="images/before-stock-preset-70.png" alt="Stock preset: Left and Right aux fans at 70%" width="380"> | <img src="images/after-fixed-preset-30.png" alt="Fixed preset: Left and Right aux fans at 30%" width="380"> |
  | Aux fans at 70%. The 30% setting has no effect. | Aux fans at 30%. |

  I also printed PETG with the fixed preset and Bambu's PETG aux fan setting of 0%. After
  the first few layers, both aux fans went to 0% and stayed there.

- **In the G-code.** Slice, export the plate's G-code, and search for `M142 P1`. The `U`
  and `V` values equal the aux fan setting. A setting of 30% gives `U0.3 V0.3`.

## Notes and limits

- The presets don't change the first layer. On the first layer the aux fans run at the
  Initial layer fan speed, which is 40% by default. They run at 100% while the printer
  heats up.
- Bambu does not document `M142`. BossBaby worked out what `U` and `V` do by testing. In
  the forum thread, ilovesteak reports that the printer still turns the fans up on its
  own at times.
- Lower aux fan speeds let the closed chamber get warmer. For PLA, keep the aux fan
  setting at 20 to 30% instead of 0%, to avoid heat creep and clogs.
- I built the presets from Bambu Studio 02.09.02.65, profile version 02.09.00.89. I
  tested only the 0.4 preset on a printer. The 0.2, 0.6 and 0.8 presets use the same
  G-code and inherit from Bambu's matching nozzle presets.

## Rebuilding after a Bambu Studio update

Bambu may change these templates. `make_presets.py` rebuilds the presets from your
installed Bambu Studio. It stops with an error if the templates no longer match what it
expects.

```sh
python3 make_presets.py                      # macOS or Windows default install
python3 make_presets.py --profiles "PATH/TO/Bambu Studio/resources/profiles"
```

The script needs Python 3.8 or later and no other packages.

## License

The G-code in the presets comes from [Bambu Studio](https://github.com/bambulab/BambuStudio),
which uses the AGPL-3.0 license, so this repository uses it too. See [LICENSE](LICENSE).
This project is not affiliated with Bambu Lab. Use it at your own risk.
