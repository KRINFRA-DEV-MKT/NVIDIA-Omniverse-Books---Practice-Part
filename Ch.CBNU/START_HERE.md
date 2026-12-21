# 충북대학교 NVIDIA Omniverse 교육 · 실습 시작하기

1일차에는 형상을 조립하고, 2일차에는 조건을 바꿔 운동을 측정합니다. 마지막에 충돌과 열해석 결과를 읽고 조별 설계 검토를 진행합니다.

**수업 전** · [강사용 진행표](docs/MECHANICS.md) · [기본 환경](docs/SETUP.md) · [Kit-CAE 파일 생성](cae/README.md) · [교육생 기록지](docs/WORKSHEET.md)

[차량 10대](../Ch.1/Fleet.md) · [낙하 시험 장면](impact_lab/DropLab.usda) · [충돌·열해석](cae/README.md) · [협업](day2/part8_nucleus/GUIDE.md)

## Day 1

| 시간 | Part | 가이드 |
|---|---|---|
| 09:30 ~ 11:00 | Part 1. Orientation | [GUIDE](day1/part1_orientation/GUIDE.md) |
| | Part 2. Omniverse App UI 설명 / 조작 실습 | [GUIDE](day1/part2_ui/GUIDE.md) |
| 11:15 ~ 12:30 | Part 3. OpenUSD 설명 | [GUIDE](day1/part3_openusd/GUIDE.md) |
| | Part 4. Omniverse를 통한 USD 기능 실습 | [GUIDE](day1/part4_usd_features/GUIDE.md) |
| 13:30 ~ 15:00 | Part 5. 3D CAD 데이터 활용 및 Omniverse 기능 실습 | [GUIDE](day1/part5_cad/GUIDE.md) |
| 15:15 ~ 16:45 | Part 6. 2륜 모바일 로봇 제작 | [가이드](day1/part6_robot/GUIDE.md) · [복구본](shared/assets/two_wheel/Robot.usda) |
| 16:45 ~ 17:00 | Q&A | 2륜과 4륜의 지지점 비교 |

## Day 2

| 시간 | Part | 자료 |
|---|---|---|
| 09:30 ~ 11:00 | 1. 물리 시뮬레이션과 필요 속성 · 2. Collider, Rigid Body, Mass | [Ch.1](../Ch.1/ReadMe.md) · [Ch.2 센서 모듈](../Ch.2/KukaArm1.usda) |
| 11:15 ~ 12:30 | 3. Simulation Ready Asset · 4. CAD Import, Hierarchy 구조화 | [Ch.3 원본](../Ch.3/BX200L-C001.usd) · [물성 적용본](../Ch.3/BX200L-C001_ver2.usd) |
| 13:30 ~ 14:10 | 5. Script Editor로 주행 결과 조회 및 시험 조건 변경 | [진행표](docs/MECHANICS.md) · [17번](scripts/17_fleet_snapshot.py) · [15번](scripts/15_drop_setup.py) |
| 14:10 ~ 15:00 | 6. 낙하 시험 자동화와 반등 그래프 | [16번](scripts/16_drop_measure.py) · [측정 예시](impact_lab/reference/gap.svg) |
| 15:15 ~ 16:20 | 7. 가상 센서, 범퍼 충돌, GB300 열 분포 | [실습 순서](cae/README.md) |
| 16:20 ~ 16:50 | 8. USD 구조화와 Nucleus 협업 | [조별 실습](day2/part8_nucleus/GUIDE.md) |
| 16:50 ~ 17:00 | Q&A | 조건·관찰·한계 한 문장씩 발표 |

두 날 모두 11:00~11:15와 15:00~15:15는 휴식, 12:30~13:30은 점심입니다. 블록 안의 세부 분 단위 배분은 권장안입니다.

![같은 입력으로 주행하는 10대](../Ch.1/Fleet_preview.png)

![4개 시험 조건](impact_lab/preview.png)

## 보충과 복구

기존 단일 장비 과정은 아래에 유지했습니다. 별도 보충안의 배정 시간은 위 시간표에 합산하지 않습니다.

- [체크포인트](checkpoints/SCENES.md) · [기존 Prim 실습](day2/part5_python/GUIDE.md) · [조건 기록](day2/part6_automation/GUIDE.md) · [가상 설비 경보](day2/part7_digital_twin/GUIDE.md)
- [OpenUSD 협업 심화](day1/part6_collaboration/GUIDE.md) · [미니 프로젝트](docs/TEAM_PROJECT.md) · [Kit-CAE 상세 가이드](docs/KIT_CAE.md) · [자료 출처](docs/SOURCES.md)
- 전체 실습에는 Ch.1~3과 Ch.CBNU가 같은 상위 폴더에 있어야 합니다. Kit-CAE 원본 샘플은 별도입니다. Python 파일은 Isaac Sim Script Editor에서 전체 실행합니다. 비동기 작업은 [06번](scripts/06_stop_tasks.py)으로 중단합니다.
