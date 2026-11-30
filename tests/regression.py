"""Run with CPython 3.14: regression.py unpacked-package path-to-python313.exe"""
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile

from PIL import Image, ImageFont


def launch(*args, env=None, ok=True):
    result = subprocess.run([str(package / "mcgs.cmd"), *map(str, args)], env=env,
                            capture_output=True, encoding="utf-8", errors="replace")
    assert (result.returncode == 0) == ok, (args, result.stdout, result.stderr)
    return result


def launcher_tests(tmp, incompatible):
    env = os.environ.copy()
    env.pop("MCGS_PYTHON", None)
    system = Path(os.environ["SystemRoot"]) / "System32"
    env["PATH"] = os.pathsep.join(map(str, [incompatible.parent, system]))
    default = subprocess.check_output(["cmd", "/c", "python --version"], env=env, text=True)
    assert default.startswith("Python 3.13."), default
    failure = launch("--help", env=env, ok=False)
    assert "winget install" in failure.stderr and "MCGS_PYTHON" in failure.stderr
    venv = tmp / "compatible python"
    subprocess.run([sys.executable, "-m", "venv", "--without-pip", venv], check=True)
    custom = venv / "Scripts" / "python.exe"
    env["PATH"] += os.pathsep + str(custom.parent)
    assert str(custom).lower() in launch("--help", env=env).stderr.lower()
    env["PATH"] = str(system)
    env["MCGS_PYTHON"] = str(custom)
    assert str(custom).lower() in launch("--help", env=env).stderr.lower()
    env["MCGS_PYTHON"] = str(incompatible)
    assert "Invalid MCGS_PYTHON" in launch("--help", env=env, ok=False).stderr
    del env["MCGS_PYTHON"]
    env["PATH"] = os.pathsep.join(map(str, [incompatible.parent, system, system.parent]))
    assert "CPython 3.14." in launch("--help", env=env).stderr
    print(default.strip(), "-> PATH, custom path, py -3.14 and incompatible-only cases passed")


def layout_tests(tmp):
    spec = runpy.run_path(str(package / "examples/microgrid/generate.py"))["build"]()
    assert spec["resolution"] == [1024, 600]
    for window in spec["windows"]:
        targets = []
        objects = window["objects"]
        for index, obj in enumerate(objects):
            assert obj["type"] != "bitmap"
            for x, y in obj.get("points", []):
                assert 0 <= x < 1024 and 0 <= y < 600
            if "rect" not in obj:
                continue
            x, y, w, h = obj["rect"]
            assert 0 <= x < x+w <= 1024 and 0 <= y < y+h <= 600
            if obj["type"] not in ("button", "mulbtn", "slider"):
                continue
            for above in objects[index+1:]:
                if "rect" in above:
                    a, b, c, d = above["rect"]
                    assert x+w <= a or a+c <= x or y+h <= b or b+d <= y, (obj, above)
            targets.extend(action["open"] for action in obj.get("up", []) if "open" in action)
        assert targets == ["总览", "储能", "趋势", "报警"]
    overview = spec["windows"][0]["objects"]
    for name in ["光伏阵列 PV", "电池簇 BESS", "PCS 变流器", "公共电网", "厂区重要负载"]:
        assert any(obj.get("text") == name and obj["type"] == "label" for obj in overview)
    assert any(obj.get("points") == [[152, 230], [284, 230]] for obj in overview)
    # Device labels must fit within their native boxes at the specified pixel size.
    for obj in overview:
        if obj["type"] != "label":
            continue
        x, y, w, h = obj["rect"]
        if 190 <= y < 345 and x < 650:
            font_name = "msyhbd.ttc" if obj.get("bold") else "msyh.ttc"
            font = ImageFont.truetype(str(Path(os.environ["SystemRoot"]) / "Fonts" / font_name), obj["size"])
            left, top, right, bottom = font.getbbox(obj["text"])
            assert right-left+10 <= w and bottom-top <= h, obj
    for index in (0, 3):
        buttons = spec["windows"][index]["objects"]
        assert ["!AnswerAlm(电池温度,-1)"] in [obj.get("script") for obj in buttons]
    # Reintroduce the historical layout with ten overlaid labels.
    image = tmp / "flow.png"
    Image.new("RGB", (620, 194)).save(image)
    overlay = [{"type": "bitmap", "rect": [20, 160, 620, 194], "image": str(image)}]
    overlay += [{"type": "label", "text": str(i), "rect": [30 + 55*i, 230, 40, 24]} for i in range(10)]
    spec["windows"][0]["objects"] = overlay
    fixture = tmp / "covered.json"
    fixture.write_text(json.dumps(spec), encoding="utf-8")
    result = json.loads(launch("check", "spec", fixture, "--no-build", "--strict-images", "--json", ok=False).stdout)
    assert any("10 other controls" in item["message"] for item in result["items"]), result
    spec["windows"][0]["objects"] = [dict(overlay[0], rect=[10, 10, 24, 24])] + overlay[1:]
    fixture.write_text(json.dumps(spec), encoding="utf-8")
    assert json.loads(launch("check", "spec", fixture, "--no-build", "--strict-images", "--json").stdout)["ok"]
    print("Four-page bounds, touch targets, native flow, acknowledgement and ten-control negative case passed")


if __name__ == "__main__":
    package = Path(sys.argv[1]).resolve()
    with tempfile.TemporaryDirectory() as directory:
        launcher_tests(Path(directory), Path(sys.argv[2]).resolve())
        layout_tests(Path(directory))
