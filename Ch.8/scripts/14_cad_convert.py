"""Script Editor에서 이 파일 전체를 실행하세요. STEP CAD를 USD로 변환하고 결과를 점검합니다.

Day 1 Part 5에서 GUI 변환(Convert Options)과 같은 설정을 코드로 실행합니다.
변환은 비동기로 진행되므로 Console에 "[3/3] 점검" 결과가 나올 때까지 기다립니다.

주의: HOOPS 변환기(hoops_core)를 Isaac Sim 프로세스 안에서 직접 호출하면
네이티브 코드가 충돌하여 Isaac Sim이 통째로 꺼집니다. 그래서 GUI 변환과 똑같이
별도의 kit 프로세스를 띄워 변환하고, Isaac Sim은 결과만 기다립니다.
"""

def main():
    import asyncio
    import json
    import subprocess
    import tempfile
    from pathlib import Path
    import carb.settings
    import carb.tokens
    import omni.ext
    import omni.kit.app
    from pxr import Usd, UsdGeom

    ROOT = Path.home() / "NVIDIA-Omniverse-Books---Practice-Part" / "Ch.CBNU"
    INPUT = ROOT / "shared/assets/cad/BX200L-C001.stp"
    OUTPUT = ROOT / "outputs/cad_import.usd"     # 원본 USD와 다른 이름으로 저장합니다.
    REFERENCE = ROOT / "shared/assets/cad/BX200L-C001.usd"

    # GUI의 Convert Options와 같은 값입니다 (omni.kit.converter.hoops_core 511.x 기준 키 이름).
    OPTIONS = {
        "upAxis": 2,           # Override Up-Axis: Z-Axis (0=원본 파일 축, 1=Y, 2=Z)
        "iUpAxis": 2,          # upAxis와 같은 값을 함께 넣어야 Z-up이 적용됩니다.
        "dMetersPerUnit": 1.0, # Unit: Meters (0.0이면 원본 단위 유지)
        "instancingStyle": 0,  # Instancing Style: None (0=None, 1=Reference, 2=Instanceable)
        "tessLOD": 2,          # Tessellation: 기본값 (0=매우 낮음 ~ 4=매우 높음)
    }

    if not INPUT.is_file():
        raise RuntimeError(f"CAD 파일이 없습니다: {INPUT}\n"
                           "저장소가 ~/NVIDIA-Omniverse-Books---Practice-Part 에 있는지, "
                           "터미널에서 git pull로 최신 상태를 받았는지 확인하세요.")
    if OUTPUT.exists():
        raise RuntimeError(f"이미 결과가 있습니다. OUTPUT 이름을 바꾸세요: {OUTPUT}")
    OUTPUT.parent.mkdir(exist_ok=True)

    # GUI 변환기가 쓰는 실행 스크립트(launch_hoops_app.py) 위치를 찾습니다.
    manager = omni.kit.app.get_app().get_extension_manager()
    manager.set_extension_enabled_immediate("omni.kit.converter.hoops", True)
    ext_id = manager.get_enabled_extension_id("omni.kit.converter.hoops")
    if not ext_id:
        raise RuntimeError("CAD Converter 확장 기능을 불러올 수 없습니다. "
                           "강사가 제공한 BX200L-C001.usd로 실습을 계속합니다.")
    launch_script = Path(manager.get_extension_path(ext_id)) / "omni/kit/converter/hoops/process/launch_hoops_app.py"

    tokens = carb.tokens.get_tokens_interface()
    kit_exe = Path(tokens.resolve("${kit}")) / ("kit" + tokens.resolve("${exe_ext}"))

    # 변환기는 옵션의 키와 값을 모두 문자열로 받습니다 (JSON 파일로 전달).
    config = Path(tempfile.gettempdir()) / "cad_convert_options.json"
    config.write_text(json.dumps({key: str(value) for key, value in OPTIONS.items()}))

    args = [str(kit_exe), "--no-window"]
    for folder in carb.settings.get_settings().get("/app/exts/folders") or []:
        args += ["--ext-folder", folder]
    for folder in manager.get_folders():
        if folder["type"] == omni.ext.ExtensionPathType.COLLECTION_CACHE:
            args += ["--ext-folder", folder["path"]]
    args += [
        "--enable", "omni.kit.converter.hoops_core",
        "--exec", f"'{launch_script}' --config-path '{config}' "
                  f"--input-path '{INPUT}' --output-path '{OUTPUT}'",
        "--info",
    ]

    def report(path):
        stage = Usd.Stage.Open(str(path))
        root = stage.GetDefaultPrim() or stage.GetPseudoRoot()
        size = UsdGeom.BBoxCache(Usd.TimeCode.Default(), ["default", "render"]) \
            .ComputeWorldBound(root).ComputeAlignedRange().GetSize()
        up = UsdGeom.GetStageUpAxis(stage)
        height = size[2] if up == UsdGeom.Tokens.z else size[1]
        print(f"  file: {path.name}")
        print(f"  upAxis: {up}, metersPerUnit: {UsdGeom.GetStageMetersPerUnit(stage)}")
        print(f"  defaultPrim: {root.GetPath()}, height: {height:.3f} (stage unit)")

    async def convert():
        print("[1/3] 변환 시작 (별도 프로세스):", INPUT.name, "->", OUTPUT)
        log_path = OUTPUT.with_suffix(".convert.log")
        with open(log_path, "w") as log:
            process = subprocess.Popen(args, stdout=log, stderr=subprocess.STDOUT)
            # Isaac Sim 화면이 멈추지 않도록 프레임마다 종료 여부만 확인합니다.
            while process.poll() is None:
                await omni.kit.app.get_app().next_update_async()

        log_text = log_path.read_text(errors="ignore")
        ok = "[omni.converter.hoops_progress]*end*0*" in log_text
        print("[2/3] 변환 결과:", "성공" if ok else f"실패 (exit={process.returncode})")
        if not ok or not OUTPUT.is_file():
            print(f"결과 파일이 만들어지지 않았습니다. 로그를 확인하세요: {log_path}")
            return
        print("[3/3] 점검 - 새 변환본")
        report(OUTPUT)
        if REFERENCE.is_file():
            print("      비교 - 제공 USD (Z-up, 1 m/unit, 높이 약 2.108 m)")
            report(REFERENCE)

    asyncio.ensure_future(convert())


main()
