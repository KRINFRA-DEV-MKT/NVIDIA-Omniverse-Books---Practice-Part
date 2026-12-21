"""Kit-CAE 3.0용 로컬 장면과 EnSight 비교 자료. 제공된 bumper_beam 예제의 이진 레이아웃 전용."""
import csv
import os
import sys
from pathlib import Path

import numpy as np
from pxr import Gf, Usd, UsdGeom, Vt

here = Path(__file__).resolve().parent
data = (Path(sys.argv[1]).expanduser() if len(sys.argv) > 1 else
        Path.home() / "Downloads/kit_cae_user_guide_data").resolve() / "examples"
case = data / "01_time-varying-structural/bumper_beam.case"
rack = data / "02_simulation-data-in-context"
out = here.parent / "outputs/cae"
out.mkdir(exist_ok=True, parents=True)


def asset(path):
    return Path(os.path.relpath(path, out)).as_posix()


def array(buf, offset, n, dtype="<f4"):
    return np.frombuffer(buf, dtype, count=n, offset=offset)


def read_frame(i):
    def read(suffix):
        return (case.parent / "bumper_beam" / f"bumper_beam.{i:06d}.{suffix}").read_bytes()
    geo = read("geo")
    if not geo.startswith(b"C Binary") or b"OpenRadioss" not in geo[:240]:
        raise ValueError("Kit-CAE bumper_beam 예제를 확인하세요.")
    nn = int(array(geo, 644, 1, "<i4")[0])
    xyz = array(geo, 648, nn*3).reshape(3, nn).T.copy()
    offset, groups, indices = 648 + 12*nn, [], []
    for tag, size in [(b"quad4", 4), (b"tria3", 3)]:
        if not geo[offset:].startswith(tag):
            raise ValueError(f"{i} {offset} {geo[offset:offset+12]} {tag} 형상 형식 불일치")
        count = int(array(geo, offset+80, 1, "<i4")[0])
        indices.append(array(geo, offset+84, count*size, "<i4")-1)
        groups.append((tag, count, size))
        offset += 84 + 4*count*size
    if offset != len(geo):
        raise ValueError("지원하지 않는 추가 요소가 있습니다.")
    fields = {}
    for name in ["PlasticStrain", "PlasticStrainUpper", "PlasticStrainLower", "ContactPressure"]:
        buf = read(name)
        blocks = [(b"coordinates", nn, 1)] if name == "ContactPressure" else groups
        pos, items = 164, []
        for tag, count, _ in blocks:
            if not buf[pos:].startswith(tag):
                raise ValueError(f"{i} {name} 데이터 위치 오류")
            items.append(array(buf, pos+80, count))
            pos += 80+4*count
        fields[name] = np.concatenate(items)
        if pos != len(buf) or not np.isfinite(fields[name]).all():
            raise ValueError(f"{i} {name} 배열 오류")
    return xyz, np.concatenate(indices), [k for _, n, k in groups for _ in range(n)], fields


def build_beam():
    if "number of steps: 51" not in case.read_text():
        raise ValueError("51단계 예제가 필요합니다.")
    stage = Usd.Stage.CreateInMemory()
    UsdGeom.SetStageMetersPerUnit(stage, .001)  # 표시용 축척
    UsdGeom.SetStageUpAxis(stage, "Z")
    stage.SetStartTimeCode(0)
    stage.SetEndTimeCode(100)
    stage.SetTimeCodesPerSecond(60)
    stage.SetFramesPerSecond(60)
    mesh = UsdGeom.Mesh.Define(stage, "/Beam")
    stage.SetDefaultPrim(mesh.GetPrim())
    mesh.CreateSubdivisionSchemeAttr("none")
    mesh.CreateDoubleSidedAttr(True)
    mesh.AddRotateZOp().Set(-90)
    colors = mesh.CreateDisplayColorPrimvar("uniform")
    palette = np.array([[.015,.045,.19],[.008,.42,.68],[.08,.79,.53],[1,.75,.06],[.93,.07,.018]])
    rows = []
    for i in range(51):
        xyz, indices, counts, fields = read_frame(i)
        if i == 0:
            original = indices
            mesh.CreateFaceVertexCountsAttr(counts)
            mesh.CreateFaceVertexIndicesAttr(Vt.IntArray.FromNumpy(indices))
        if not np.array_equal(indices, original):
            raise ValueError("요소 연결이 변경되었습니다.")
        points = Vt.Vec3fArray.FromNumpy(xyz)
        mesh.GetPointsAttr().Set(points, 2*i)
        mesh.GetExtentAttr().Set(UsdGeom.PointBased.ComputeExtent(points), 2*i)
        strain = fields["PlasticStrain"]
        u = np.clip(strain / .065, 0, 1)
        rgb = np.column_stack([np.interp(u, np.linspace(0,1,5), ch) for ch in palette.T])
        colors.Set(Vt.Vec3fArray.FromNumpy(rgb.astype("f")), 2*i)
        rows.append([i, 2*i, *[float(v.max()) for v in fields.values()], int((strain > .065).sum())])
    stage.GetRootLayer().Export(str(out / "Beam_Offline.usdc"))
    with (out/"beam_summary.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["sample", "time_code", *[n+"_max" for n in fields], "elements_above_0.065"])
        writer.writerows(rows)
    base = (here/"Beam.template").read_text().replace("@bumper_beam.case@", "@"+asset(case)+"@")
    for name in fields:
        text = base.replace('"PlasticStrain"', '"'+name+'"')
        if name == "ContactPressure":
            text = text.replace("(0, 0.065)", f"(0, {max(r[5] for r in rows):.6f})")
        (out/f"Kit_{name}.usda").write_text(text)
    print("Beam:",len(xyz),"nodes,",len(counts),"elements. Last:",rows[-1])


def build_rack():
    usd, thermal = rack/"GB300.usd", rack/"compute_thermal.cgns"
    if not (usd.is_file() and thermal.is_file()):
        print("02 폴더가 없어 랙 장면을 건너뜁니다.")
        return
    (out/"Kit_GB300.usda").write_text(f'''#usda 1.0
(
    defaultPrim = "World"
    metersPerUnit = 0.01
    upAxis = "Z"
    subLayers = [@{asset(usd)}@]
)
over "World"
{{
    def "Thermal" (
        prepend apiSchemas = ["OmniSciFileFormatArgsCgnsAPI"]
        prepend payload = @{asset(thermal)}@
    ) {{}}
}}
''')


    (out/"Kit_Heat.usda").write_text((here/"Heat.template").read_text())


if __name__ == "__main__":
    build_beam()
    build_rack()
    print(out)
