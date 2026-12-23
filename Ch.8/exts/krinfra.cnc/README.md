# CNC 03 · 같은 공구 경로에서 왜 한 대만 멈출까?

![가상 수직 밀링 셀](preview.png)

## 실행

압축을 풀고 Ch.8 폴더가 보이는 위치에서 실행합니다. 기본 설치 경로는 `~/isaacsim`입니다. 다른 위치라면 ISAAC_SIM_PATH 환경 변수에 설치 폴더를 지정합니다.

```bash
bash Ch.8/RUN_CNC.sh
```

실행기가 이번 세션에만 확장 검색 폴더를 추가하고 [장면](CNC_Cell.usda)을 엽니다. 기존 Isaac Sim을 사용할 때는 Extensions 검색 경로에 Ch.8/exts를 추가하고 krinfra.cnc를 활성화한 뒤 CNC_Cell.usda를 엽니다. 창을 닫았다면 Tools → KRINFRA CNC Lab을 선택합니다. 카메라는 /World/CellView와 /World/ToolView 사이에서 전환합니다.

## 10분 실습

1. **정상 운전 3분** · [Contour.nc](data/Contour.nc)와 [Normal.csv](data/Normal.csv)를 선택하고 **Start / Reload**를 누릅니다. 1.5초에 문이 닫히고 2초에 운전이 시작됩니다. ToolView에서 경로를 확인하고 DONE 후 **Export CSV**로 저장합니다.
2. **이상 운전 4분** · NC는 그대로 두고 [Fault.csv](data/Fault.csv)로 바꿔 다시 시작합니다. 7초에 이송이 4800에서 2400 mm/min으로 줄고 10초에 정지합니다. 곧바로 **Acknowledge**를 눌러도 해제되지 않습니다. 19초까지 기다렸다가 X 위치를 기록한 뒤 다시 승인합니다. 남은 경로를 완료하고 로그를 저장합니다.
3. **판독 3분** · Ch.8/outputs/cnc_*.csv 두 개에서 같은 시각의 위치를 비교합니다. 10초에 85 °C와 7.2 mm/s가 동시에 관측됩니다. TEMP는 우선 표시된 코드입니다. 원인을 구분하려면 Fault.csv 복사본을 보관하고 10초 행의 온도만 45로 바꿔 재실행한 후 원상 복구합니다. VIB가 표시되는지 확인합니다.

![주황색으로 표시한 공구 궤적](toolpath.png)

경고는 60 °C 또는 4 mm/s 이상, 경보는 80 °C 또는 7 mm/s 이상입니다. 운전 명령 중 문이 열려도 정지합니다. 수업용 설정값입니다. 신호는 다음 행까지 유지됩니다. 경보 중에도 신호 시간은 흐릅니다. 13초에 경보 조건이 사라지고 18초에 운전 명령이 복귀합니다. 작업자 승인까지 정지는 유지됩니다.

**Hold / Resume**은 일시 정지와 재개, **Trip**은 수동 경보입니다. **Reset**은 임시 레이어를 제거합니다. 다음 시작 전에 기록을 내보내세요. 추가 실습으로 [Circle.nc](data/Circle.nc)의 두 원호를 확인합니다.

## 데이터가 장치에 반영되는 과정

- [NC 파서](krinfra/cnc/nc_parser.py)가 mm 단위 G21, G90/G91, G00/G01, XY 원호 G02/G03 및 상대 중심 I/J, F, S, M03/M04/M05, M30을 이동 구간으로 변환합니다.
- [Process Executor](krinfra/cnc/process.py)가 모의 PLC 신호와 운전 상태에 따라 각 구간의 진행량을 계산합니다.
- [Prim Manager](krinfra/cnc/prim_manager.py)가 /World/CNC의 lab 속성과 Head(Y) → X → Z → Spindle의 변환을 갱신합니다. mm를 m로 바꾸고 도어, 경광등, 패널, Toolpath를 함께 갱신합니다. 1일차에 사용한 Stage 트리에서 각 부품을 찾아보세요.
- [Kit 창](krinfra/cnc/extension.py)이 타임라인과 기록을 관리합니다. [외함](assets/Cabinet.usda), [헤드](assets/Head.usda), [고정구](assets/Fixture.usda), [패널](assets/Panel.usda)은 상대 경로로 구성되어 폴더째 이동할 수 있습니다.

이 모델은 가상 입력과 장비 상태를 연결하는 디지털 트윈 교육용 예제입니다. 주황색 선은 공구 중심의 표시 궤적입니다. 실제 절삭, 재료 제거, 열·진동 해석, 공구 교환, 실기 제어 및 PLC 통신은 포함하지 않습니다. 예제 NC를 실제 장비에 사용하지 마세요.

## 강사 사전 점검

저장소 루트에서 아래 명령을 실행합니다. 첫 명령은 Isaac Sim에서 시험 로그를 내보내고 CNC PASS를 출력합니다. 두 번째 명령은 일반 Python에서 실행합니다.

```bash
bash Ch.8/RUN_CNC.sh --check
(cd Ch.8/exts/krinfra.cnc && python3 -m unittest discover -s tests -v)
```
