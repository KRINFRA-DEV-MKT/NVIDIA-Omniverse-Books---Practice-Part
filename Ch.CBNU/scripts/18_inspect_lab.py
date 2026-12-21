"""Isaac Sim Script Editor에서 전체 실행. 현재 장면을 읽기만 합니다."""


def inspect_lab(stage):
    from collections import Counter
    from pxr import UsdGeom

    if not stage:
        raise RuntimeError("먼저 USD 장면을 여세요.")
    print("m/unit", UsdGeom.GetStageMetersPerUnit(stage))
    counts = Counter()
    for prim in stage.Traverse():
        counts[prim.GetTypeName() or "untyped"] += 1
        if prim.GetName() == "Ball":
            print(prim.GetPath(), "mass", prim.GetAttribute("physics:mass").Get())
        if prim.HasAttribute("lab:cell"):
            print(prim.GetPath())
            for attr in prim.GetAttributes():
                if attr.GetName().startswith("lab:"):
                    print(" ", attr.GetName(), attr.Get())
    print("Prim types", counts.most_common(6))


import omni.usd
inspect_lab(omni.usd.get_context().get_stage())
