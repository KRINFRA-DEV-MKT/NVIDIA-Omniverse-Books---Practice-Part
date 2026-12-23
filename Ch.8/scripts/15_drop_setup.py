"""Part 5 | DropLab.usda를 열고 Stop 상태에서 전체 실행. 아래 네 줄만 바꿔 보세요."""
# 시험기: (낙하 간격 m, 질량 kg, 반발계수)
CASES = {
    "A": (0.80, 1.0, 0.15),
    "B": (0.80, 5.0, 0.15),
    "C": (1.60, 1.0, 0.15),
    "D": (0.80, 1.0, 0.80),
}


def configure(cases):
    import math
    import omni.usd
    import omni.timeline
    from pxr import Gf, Usd, UsdGeom

    stage = omni.usd.get_context().get_stage()
    if not stage or not stage.GetPrimAtPath("/World/D/Anvil/Face"):
        raise RuntimeError("impact_lab/DropLab.usda를 여세요.")
    if not omni.timeline.get_timeline_interface().is_stopped():
        raise RuntimeError("Pause가 아닌 Stop을 먼저 누르세요.")
    if set(cases) != set("ABCD"):
        raise ValueError("A, B, C, D 네 조건을 입력하세요.")
    for key, (h, m, e) in cases.items():
        if not (0.1 <= h <= 1.6 and 0.1 <= m <= 10 and 0 <= e <= 0.9):
            raise ValueError(f"{key} 허용 범위: h 0.1~1.6 m, m 0.1~10 kg, e 0~0.9")

    # Session Layer의 변경은 장면을 닫았다 다시 열면 사라집니다.
    with Usd.EditContext(stage, stage.GetSessionLayer()):
        for key, (h, m, e) in cases.items():
            tower = stage.GetPrimAtPath("/World/" + key)
            ball = tower.GetChild("Ball")
            radius = UsdGeom.Sphere(ball).GetRadiusAttr().Get()
            ball.GetAttribute("xformOp:translate").Set(Gf.Vec3d(0, 0, 0.43 + radius + h))
            ball.GetAttribute("physics:mass").Set(float(m))
            tower.GetChild("Contact").GetAttribute("physics:restitution").Set(float(e))
            tower.GetChild("Pointer").GetAttribute("xformOp:translate").Set((-0.29, 0.201, 0.43+h))
            print(f"{key} | h={h:.2f} m, m={m:.1f} kg, e={e:.2f} | "
                  f"자유낙하 예측 t={math.sqrt(2*h/9.81):.3f} s, E={m*9.81*h:.2f} J")


configure(CASES)
