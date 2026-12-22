"""Build Bambu Studio printer presets for the Bambu Lab X2D whose aux fans follow
the filament profile's "Auxiliary part cooling fan" setting.

The stock X2D layer-change and filament-change G-code hand the aux fans to
chamber autocooling (`M142 P1 ... U<low> V<high>`) after the first layer. The
high value is hardcoded (V1.0 for PLA/TPU, V0.5 for PETG) and the low value
comes from an internal variable, so the filament's aux fan setting is ignored.
This script copies Bambu's own templates from your Bambu Studio install and
rewrites every `M142 P1` line so both values use additional_cooling_fan_speed.
Nothing else is changed.

Usage:
    python3 make_presets.py [--profiles DIR] [--out DIR]

Then in Bambu Studio, on the Prepare tab: File > Import > Import Configs.
"""
import argparse
import json
import platform
import re
import sys
from pathlib import Path

DEFAULT_PROFILES = {
    "Darwin": "/Applications/BambuStudio.app/Contents/Resources/profiles",
    "Windows": r"C:\Program Files\Bambu Studio\resources\profiles",
}
TEMPLATE_BASE = "Bambu Lab X2D 0.4 nozzle"  # all X2D nozzle sizes share these templates
NOZZLES = ["0.2", "0.4", "0.6", "0.8"]
SUFFIX = " - aux fan follows filament"

M142_P1 = re.compile(r"(M142 P1 .*?)U\{max_additional_fan/100\.0\} V[0-9.]+")


def patch(gcode, filament_id):
    value = "{additional_cooling_fan_speed[%s]/100.0}" % filament_id
    new, count = M142_P1.subn(r"\1U%s V%s" % (value, value), gcode)
    if count == 0 or "max_additional_fan" in new:
        sys.exit("The X2D templates in this Bambu Studio version look different from "
                 "what this script expects. Nothing was written.")
    return new, count


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--profiles", type=Path,
                        default=DEFAULT_PROFILES.get(platform.system()),
                        help="Bambu Studio's profiles folder (the one containing BBL.json)")
    parser.add_argument("--out", type=Path, default=Path("presets"),
                        help="folder to write the presets to (default: presets)")
    args = parser.parse_args()
    if not args.profiles or not (args.profiles / "BBL.json").exists():
        sys.exit("Bambu Studio's profiles folder not found; pass it with --profiles")

    machine = args.profiles / "BBL" / "machine"
    version = json.loads((args.profiles / "BBL.json").read_text(encoding="utf-8"))["version"]
    gcode = {}
    for key, fid in [("layer_change_gcode", "current_filament_id"),
                     ("change_filament_gcode", "next_filament_id")]:
        src = machine / f"{TEMPLATE_BASE} template {key}.json"
        text = json.loads(src.read_text(encoding="utf-8"))[key]
        gcode[key], n = patch(text, fid)
        print(f"{key}: changed {n} M142 P1 lines")

    args.out.mkdir(parents=True, exist_ok=True)
    for nozzle in NOZZLES:
        base = f"Bambu Lab X2D {nozzle} nozzle"
        if not (machine / f"{base}.json").exists():
            continue
        name = base + SUFFIX
        preset = {
            "type": "machine",
            "name": name,
            # Import Configs decides the preset kind from *_settings_id, not "type".
            "printer_settings_id": name,
            "inherits": base,
            "from": "User",
            "is_custom_defined": "0",
            "version": version,
            **gcode,
        }
        path = args.out / f"{name}.json"
        path.write_text(json.dumps(preset, indent=4) + "\n", encoding="utf-8")
        print(f"wrote {path}")


if __name__ == "__main__":
    main()
