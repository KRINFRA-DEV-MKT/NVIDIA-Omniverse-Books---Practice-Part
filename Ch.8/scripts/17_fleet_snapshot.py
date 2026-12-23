"""Fleet_WASD.usda에서 Play → 주행 → Pause 후 실행. Stop 전에 기록하세요."""
def snapshot():
    import csv
    import math
    from datetime import datetime
    from pathlib import Path
    import omni.physx
    import omni.timeline
    import omni.usd

    stage = omni.usd.get_context().get_stage()
    timeline = omni.timeline.get_timeline_interface()
    if not stage or not stage.GetPrimAtPath("/World/Car5B/Robot/body") or timeline.is_stopped():
        raise RuntimeError("Ch.1/Fleet_WASD.usda를 열고 주행 후 Pause에서 실행하세요.")
    if timeline.is_playing():
        raise RuntimeError("먼저 Pause를 눌러 비교 시점을 고정하세요.")
    physx = omni.physx.get_physx_interface()
    rows = []
    for i in range(10):
        name = f"Car{i//2+1}{'AB'[i%2]}"
        lane = stage.GetPrimAtPath("/World/" + name)
        body = lane.GetChild("Robot").GetChild("body")
        pose = physx.get_rigidbody_transformation(str(body.GetPath()))
        if not pose["ret_val"]:
            raise RuntimeError(f"{name}의 PhysX 좌표가 없습니다.")
        x, y, z, w = pose["rotation"]  # PhysX의 순서는 xyzw
        yaw = math.degrees(math.atan2(2*(w*z+x*y), 1-2*(y*y+z*z)))
        dx, dy = [pose["position"][j] - lane.GetAttribute("xformOp:translate").Get()[j]
                  for j in (0, 1)]
        mu = lane.GetChild("TireGrip").GetAttribute("physics:dynamicFriction").Get()
        com = body.GetAttribute("physics:centerOfMass").Get()
        rows.append([name, timeline.get_current_time(), mu, *com, dx, dy, yaw])
        print(f"{name}  μ={mu:.2f}   ΔX={dx:+.2f} m   ΔY={dy:+.2f} m   yaw={yaw:+.1f}°")
    root = Path(stage.GetRootLayer().realPath).parent
    if not root.is_dir() or not stage.GetRootLayer().realPath:
        raise RuntimeError("CSV 저장에는 로컬 장면이 필요합니다.")
    out = root / "outputs" / datetime.now().strftime("fleet_%Y%m%d_%H%M%S_%f.csv")
    out.parent.mkdir(exist_ok=True)
    with out.open("x", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["vehicle", "timeline_s", "mu", "body_com_x", "body_com_y", "body_com_z",
                         "dx_m", "dy_m", "yaw_deg"])
        writer.writerows(rows)
    print(out)


snapshot()
