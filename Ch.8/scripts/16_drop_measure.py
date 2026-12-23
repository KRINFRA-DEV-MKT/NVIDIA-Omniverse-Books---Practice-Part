"""Part 6 | DropLab.usda의 구 중심 높이를 물리 스텝마다 기록합니다. Isaac Sim 6.2용."""
def launch():
    import asyncio
    import csv
    import math
    import time
    from datetime import datetime
    from pathlib import Path
    import omni.kit.app
    import omni.physics.core
    import omni.physx
    import omni.timeline
    import omni.usd

    ctx = omni.usd.get_context()
    stage = ctx.get_stage()
    timeline = omni.timeline.get_timeline_interface()
    if not stage or not stage.GetPrimAtPath("/World/D/Anvil/Face"):
        raise RuntimeError("로컬 impact_lab/DropLab.usda를 여세요.")
    if not timeline.is_stopped():
        raise RuntimeError("Stop 후 실행하세요.")
    if any(t.get_name().startswith("alpha_workshop_") and not t.done() for t in asyncio.all_tasks(asyncio.get_event_loop())):
        raise RuntimeError("다른 실습이 실행 중입니다. 06_stop_tasks.py로 중단하세요.")
    path = stage.GetRootLayer().realPath
    if not path or not Path(path).is_file():
        raise RuntimeError("CSV를 저장하려면 로컬 파일에서 실행하세요.")
    folder = Path(path).parent.parent / "outputs" / datetime.now().strftime("drop_%Y%m%d_%H%M%S_%f")
    cases = {}
    for key in "ABCD":
        tower = stage.GetPrimAtPath("/World/" + key)
        ball = tower.GetChild("Ball")
        h = ball.GetAttribute("xformOp:translate").Get()[2] - 0.55
        cases[key] = (h, ball.GetAttribute("physics:mass").Get(),
                      tower.GetChild("Contact").GetAttribute("physics:restitution").Get())
    samples = [(0.0, *(p[0] for p in cases.values()))]
    errors = []
    physx = omni.physx.get_physx_interface()

    def measure(dt, context):
        if errors or samples[-1][0] >= 1.55:
            return
        try:
            row = [samples[-1][0] + dt]
            for key in cases:
                pose = physx.get_rigidbody_transformation(f"/World/{key}/Ball")
                if not pose["ret_val"]:
                    raise RuntimeError(f"{key} 강체 좌표를 읽지 못했습니다.")
                row.append(float(pose["position"][2]) - 0.55)
            samples.append(tuple(row))
        except Exception as exc:
            errors.append(exc)

    def save():
        folder.mkdir(parents=True, exist_ok=False)
        with (folder / "history.csv").open("w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["time_s", "A_gap_m", "B_gap_m", "C_gap_m", "D_gap_m"])
            writer.writerows(samples)
        curves = []
        with (folder / "summary.csv").open("w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["tower", "gap_m", "mass_kg", "restitution", "ideal_time_s",
                             "ideal_energy_J", "bottom_time_s", "first_rebound_m"])
            for i, (key, (h, m, e)) in enumerate(cases.items(), 1):
                z = [r[i] for r in samples]
                # 첫 하강 뒤 국소 최솟값과 첫 반등의 정점. 접촉력은 측정하지 않습니다.
                low = next((j for j in range(1, len(z)-1)
                            if z[j] < 0.03 and z[j-1] > z[j] <= z[j+1]), None)
                if low is None:
                    raise RuntimeError(f"{key} 최저점 미검출. history.csv와 충돌체를 확인하세요.")
                high = next((j for j in range(low+1, len(z)-1) if z[j+1] <= z[j]), len(z)-1)
                t, peak = samples[low][0], max(0.0, z[high])
                writer.writerow([key, h, m, e, math.sqrt(2*h/9.81), m*9.81*h, t, peak])
                print(f"{key} | 첫 최저점 {t:.4f} s | 반등 {peak:.3f} m")
                coords = " ".join(f"{64+500*r[0]:.1f},{390-200*r[i]:.2f}" for r in samples)
                color = ["#007c84", "#242e51", "#c66603", "#d13648"][i-1]
                dash = 'stroke-dasharray="5 6"' if key == "B" else ""
                curves.append(f'<polyline fill="none" stroke="{color}" stroke-width="3" {dash} points="{coords}"/>'
                              f'<text x="{67+190*(i-1)}" y="460" fill="{color}">{key} · {m:g} kg · e={e:.2f}</text>')
        grid = "".join(f'<path stroke="#d6dee8" d="M64 {390-80*j}h780"/>'
                       f'<text x="20" y="{395-80*j}">{.4*j:.1f}</text>' for j in range(5))
        ticks = "".join(f'<text x="{55+125*j}" y="415">{.25*j:g}</text>' for j in range(7))
        svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 890 490" font-family="sans-serif" '
               'font-size="16"><rect width="100%" height="100%" fill="white"/>'
               '<text x="64" y="36" font-size="21">Impact Lab  /  Gap (m)</text>'
               '<text x="790" y="438">Time (s)</text>' + grid + ticks + "".join(curves) + '</svg>')
        (folder / "gap.svg").write_text(svg, encoding="utf-8")
        print("저장 완료:", folder)

    async def run():
        app = omni.kit.app.get_app()
        start = time.monotonic()
        sub = omni.physics.core.get_physics_simulation_interface().subscribe_physics_on_step_events(
            pre_step=False, order=0, on_update=measure)
        try:
            timeline.set_current_time(0)
            timeline.play()
            while samples[-1][0] < 1.55:
                await app.next_update_async()
                if errors:
                    raise errors[0]
                if ctx.get_stage() != stage or not timeline.is_playing():
                    print("측정을 중단했습니다.")
                    return
                if time.monotonic() - start > 60:
                    raise TimeoutError("PhysicsScene과 재생 상태를 확인하세요.")
            save()
        finally:
            sub = None
            if ctx.get_stage() == stage:
                timeline.stop()

    asyncio.get_event_loop().create_task(run(), name="alpha_workshop_drop")


launch()
