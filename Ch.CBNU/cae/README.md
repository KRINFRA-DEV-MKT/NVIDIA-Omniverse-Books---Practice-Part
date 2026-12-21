# Day 2 Part 7 · 장비 경보에서 해석 결과까지

**13:30~15:00** · [2일차 진행표](../docs/DAY2.md)와 [예제 1~4 가이드](../docs/KIT_CAE.md)를 따릅니다. 아래 준비 파일은 예제 1과 2용입니다. 하단의 시간 배분은 심화 활동을 위한 선택안입니다.

## 강사 준비 · 수업 시작 전

이 PC에는 Kit-CAE 3.0.1과 샘플이 준비되어 있습니다. 다른 PC는 동일한 샘플 폴더 구조를 준비합니다. 강사가 한 번 실행해 둔 장면은 `Ch.CBNU/outputs/cae/`에 있습니다. 저장소로 옮길 때 이 출력 폴더는 Git에서 제외됩니다. 각 PC의 저장소 루트에서 다음 명령으로 다시 생성할 수 있습니다.

```bash
./Ch.CBNU/cae/PREPARE.sh "$HOME/Downloads/kit_cae_user_guide_data"
~/kit-cae/_build/linux-x86_64/release/omni.cae.kit.sh
```

스크립트는 Isaac Sim의 `python.sh`와 NumPy, OpenUSD를 사용합니다. 같은 이름의 생성 파일을 갱신하므로 개인 결과는 다른 이름으로 저장합니다. 원본 샘플은 수정하지 않습니다. 다른 경로에 복사하면 PREPARE를 다시 실행합니다. `.case` 파일과 하위 51세트, `GB300.usd`와 `compute_thermal.cgns`를 함께 유지합니다.

| 열 파일 | 앱 | 용도 |
|---|---|---|
| `Kit_PlasticStrain.usda` | Kit-CAE | 변형 형상과 요소별 소성변형률 |
| `Kit_PlasticStrainUpper.usda` / `Kit_PlasticStrainLower.usda` | Kit-CAE | 셸 상·하면 비교 |
| `Kit_ContactPressure.usda` | Kit-CAE | 절점 접촉압력 |
| `Kit_GB300.usda` | Kit-CAE | 랙 형상과 CGNS만 불러온 시작본 |
| `Kit_Heat.usda` | Kit-CAE | Temperature를 NanoVDB Volume으로 표시한 완성본 |
| `Beam_Offline.usdc` | Isaac Sim | 원본 51개 형상과 소성변형률 색상을 저장한 복구본 |
| `beam_summary.csv` | 스프레드시트 | 시간 인덱스별 각 필드 최댓값과 범례 상한 초과 요소 수 |

Kit-CAE용 장면은 원본 데이터와 전용 Operator가 필요합니다. 오프라인 파일은 별도로 열 수 있습니다. 오프라인에서는 `/Beam` 선택 후 F를 누릅니다. 색 범위는 0~0.065이고 팔레트는 Kit와 다릅니다. 축척은 보기 편하도록 0.001 m/unit으로 설정한 표시용 가정입니다. 길이나 시간 단위가 확인되기 전에는 충돌 속도를 계산하지 않습니다.

## 선택 10분 · 센서 한 개로 고장 위치까지 알 수 있을까?

[CNC 셀 실습](../exts/cbnu.cnc/README.md)을 실행합니다. 정상 운전 3분, 동일 경로에 이상 신호 적용 4분, 로그 판독 3분으로 진행합니다. “온도와 진동이 함께 상승했을 때 화면의 경보 하나만으로 고장 원인을 단정할 수 있을까요?”를 묻습니다.

**CNC 실행이 어려운 PC의 대체 실습**

Isaac Sim에서 [03_physics](../checkpoints/03_physics.usda)를 열고 Stop에서 [05_replay_status](../scripts/05_replay_status.py)를 실행합니다. [가상 CSV](../shared/data/equipment_status.csv)의 4초와 5초를 비교합니다. 4초에는 80°C, 5초에는 진동 7 mm/s가 각각 경보를 유지하는 이유입니다. 마지막 정상 상태 한 장으로는 이 두 사건을 알 수 없습니다. 임계값은 수업용 가정입니다.

## 심화 35분 · 범퍼 빔 충돌

원본 EnSight Gold 헤더에는 **OpenRadioss bumper beam crash**가 기록돼 있습니다. LS-DYNA 후처리 경험에서 익숙한 셸, 접촉, 적분층과 연결해 설명합니다. 이 실습에서는 저장된 결과를 읽습니다. LS-DYNA 입력 덱이나 재료 카드, 해석 실행은 포함하지 않습니다.

1. **5분** · `Kit_PlasticStrain.usda`를 엽니다. `/World/Plot`을 선택하고 F를 누릅니다. 데이터는 `/World/Beam/bumper_beam`, 표시용 Faces는 `/World/Plot`에 있습니다. 데이터가 처음 로드될 때는 잠시 기다립니다.
2. **10분** · 타임코드 0, 50, 100을 차례로 봅니다. 소스 인덱스는 0, 25, 50입니다. 60 time codes/s와 Scale 1/30으로 표시했습니다. 원본 `.case`에는 물리 시간 목록이 없으므로 100/60초를 실제 충돌 시간으로 읽지 않습니다.
3. **8분** · `Plot/Materials/ScalarColor/Shader`의 domain을 0~0.065에서 0~0.55로 넓힙니다. 100에서 0.065를 넘는 요소는 401개입니다. 같은 색으로 포화된 영역 안에 차이가 있는지 확인합니다. 0.065는 표시 상한이며 파손 기준이 아닙니다.
4. **7분** · 두 명이 Upper와 Lower를 각자 열고 같은 시점·같은 범례에서 비교합니다. 마지막 시점의 전역 최댓값은 각각 약 0.4333과 0.5413입니다. 두 최댓값이 같은 요소에서 발생했다고 가정하지 않습니다. 셸 법선과 층 정의가 없으면 상면을 무조건 인장면이라고 부를 수 없습니다.
5. **5분** · `Kit_ContactPressure.usda`에서 타임코드 26과 100을 비교합니다. CSV에서 압력 최댓값은 저장 인덱스 13에서 약 86.23, 마지막에서 약 6.46입니다. 압력 단위는 파일만으로 확정하지 않습니다. 압력이 낮아진 뒤에도 소성변형률이 남는 이유를 설명합니다. 절점 압력을 요소 변형률과 행 번호로 직접 대응시키지 않습니다.

## 예제 2 · 20분 · 랙의 어느 부분에 센서를 붙일까?

1. `Kit_GB300.usda`에서 랙과 `/World/Thermal/Base/Zone/Elements`를 확인합니다. 장비 형상과 해석 격자는 별도 파일입니다.
2. [기존 상세 가이드의 예제 ②](../docs/KIT_CAE.md)를 따라 Volume을 만들거나 `Kit_Heat.usda`를 엽니다. 완성본은 `/World/Heat`에 Temperature, 최대 해상도 128, 고정 범례 31~37을 사용합니다.
3. Heat를 숨겼다가 표시하고 랙 주변 고온 영역을 찾습니다. Colormap의 Domain을 원본 전체 범위 24.4468~39.1464로 넓힙니다. 원본은 57,091개 셀에 정의된 정상상태 데이터입니다. 해상도를 바꾸어도 원본 셀 수는 그대로입니다.
4. 한 조당 센서 후보 위치 두 곳을 정합니다. 한 곳은 고온 영역, 다른 곳은 비교 기준으로 삼고 위치를 선택한 이유를 적습니다. 이 정상상태 결과에서 경보 발생 시각을 추정할 수 없는 이유도 적습니다.

**진행이 느릴 때**는 Upper와 Lower를 조별로 나눠 열고, 랙은 완성본 한 장으로 설명합니다. 원본을 직접 Import하는 과정은 [상세 안내](../docs/KIT_CAE.md)를 참고합니다.
