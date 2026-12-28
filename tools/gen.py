# -*- coding: utf-8 -*-
"""gen.py — 从 spec.json 生成 data.json（幂等）"""
import os, json

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

INPUT_SETS = {
    "collision": [
        {"key": "a", "label": "甲车质量", "unit": "kg", "min": 200, "max": 3000, "step": 50},
        {"key": "b", "label": "乙车质量", "unit": "kg", "min": 200, "max": 3000, "step": 50},
        {"key": "c", "label": "甲车初速", "unit": "m/s", "min": -30, "max": 30, "step": 0.5},
        {"key": "d", "label": "乙车初速", "unit": "m/s", "min": -30, "max": 30, "step": 0.5},
        {"key": "e", "label": "恢复系数 e", "unit": "", "min": 0, "max": 1, "step": 0.05},
    ],
    "bounce": [
        {"key": "a", "label": "小球质量", "unit": "kg", "min": 1, "max": 5000, "step": 10},
        {"key": "b", "label": "初始高度", "unit": "m", "min": 0.1, "max": 10, "step": 0.1},
        {"key": "c", "label": "重力加速度", "unit": "m/s²", "min": 1, "max": 20, "step": 0.01},
        {"key": "d", "label": "反弹次数上限", "unit": "次", "min": 1, "max": 6, "step": 1},
        {"key": "e", "label": "恢复系数 e", "unit": "", "min": 0, "max": 1, "step": 0.05},
    ],
}


def main():
    sp = json.load(open(os.path.join(ROOT, "spec.json"), encoding="utf-8"))
    scene = sp.get("scene_key") or sp["scene"]
    inputs = [dict(x) for x in INPUT_SETS[scene]]
    d0 = sp["presets"][0]
    for it, val in zip(inputs, [d0[2], d0[3], d0[4], d0[5], d0[6]]):
        it["value"] = val
    presets = [{"id": p[0], "name": p[1], "a": p[2], "b": p[3], "c": p[4], "d": p[5], "e": p[6]} for p in sp["presets"]]
    data = {"scene": scene, "title": sp["title"], "subtitle": sp["subtitle"],
            "unit": {"mass": "kg", "velocity": "m/s", "energy": "J"}, "inputs": inputs, "presets": presets}
    with open(os.path.join(ROOT, "data.json"), "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(data, ensure_ascii=False, indent=1) + "\n")
    print("gen: data.json presets=%d inputs=%d scene=%s" % (len(presets), len(inputs), scene))


if __name__ == "__main__":
    main()
