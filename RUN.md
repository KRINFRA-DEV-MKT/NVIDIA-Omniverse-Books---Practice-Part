# Ch.1~8 실습 실행 안내

저장소 루트에서 `./RUN.sh 장번호 실습ID`를 입력합니다. 각 장의 `RUN.sh`에서는 장번호를 생략합니다. ID를 생략하면 실행 가능한 목록과 파일 경로가 표시됩니다.

```bash
./RUN.sh --list
./Ch.8/RUN.sh --list
./RUN.sh 1 fleet
./Ch.8/RUN.sh 07
./Ch.8/RUN.sh 08 --headless
./RUN.sh --check
```

- Ubuntu, Bash, Python 3 및 Isaac Sim 6.2 기준입니다. 설치 경로는 기본 `~/isaacsim`이며 `ISAAC_SIM_PATH`로 변경합니다. Ch.8 일부 스크립트는 `~/NVIDIA-Omniverse-Books---Practice-Part/Ch.8`에서 데이터를 찾습니다.
- `--check`는 등록 파일과 Python·Bash 문법을 검사합니다. 설치, ROS 발행, 시뮬레이션, 학습은 시작하지 않습니다. 실제 창 없는 실행은 `--headless`를 사용합니다. 결과를 쓰는 실습은 이때도 파일을 생성합니다.
- GUI에서는 실습마다 새 Isaac Sim을 시작합니다. 기존 창의 변경 사항을 이어서 사용하려면 같은 창의 **Practice** 버튼을 이용하거나 별도 USD로 저장한 후 `--stage`로 지정합니다. 시뮬레이션과 주행은 안내에 따라 Play를 누릅니다.
- 기존 예제의 저장 규칙을 따릅니다. Ch.6과 Ch.8에서 동일 이름의 결과를 갱신할 수 있으므로 보존할 결과는 먼저 다른 이름으로 저장하세요.

## 장별 실행 ID

| 장 | ID | 내용 |
|---|---|---|
| 1 | `robot`, `fleet`, `ros` | [4륜 로봇](Ch.1/ReadMe.md), [차량 10대](Ch.1/Fleet.md), 별도 터미널의 rqt 조종기 |
| 2 | `sensor`, `telemetry` | 센서 모듈과 온도 속성 갱신 |
| 2, 8 | `01_local`, `02_over_root`, `03_inherits`, `04_variant`, `05_reference`, `06_payload`, `07_specializes`, `08_combined` | 각 장의 LIVERPS 장면. 개별 레이어는 --list에서 선택합니다. 02b는 단독으로 형상이 없어 합성 결과는 02_over_root에서 봅니다. |
| 3 | `cad`, `v2`, `lula`, `convert` | BX200L 두 버전, [LULA](Ch.3/LULA/README.md), Ch.8의 동일한 STEP 사본을 이용한 HOOPS 변환 |
| 4 | `dofbot`, `v2`, `ros2`, `turtlebot3`, `relay` | 로봇 장면 및 별도 터미널의 ROS 중계. 원격 USD 참조는 네트워크가 필요합니다. |
| 5 | `camera`, `publish`, `relay` | 30 Hz 설정, 실제 조인트 명령 발행, 토픽 중계 |
| 6 | `quick`, `dataset` | Replicator 3프레임 또는 20프레임을 `~/_out_basic_writer_rand`에 저장 |
| 7 | `prepare`, `install`, `verify`, `tasks` | uv 및 Isaac Lab 설치, 버전과 태스크 확인 |
| 7 | `smoke`, `train`, `play`, `evaluate`, `tensorboard` | Cartpole 학습, 재생, 평가, 로그 |
| 7 | `dofbot-ready`, `dofbot-train`, `dofbot-play` | Dofbot 저장소 준비, 학습, 재생 |

Ch.1의 `ros`는 필요시 sudo로 rqt를 설치합니다. ROS 2 발행과 중계는 연결된 로봇과 네임스페이스를 확인한 뒤 사용하세요. Ch.7은 홈 폴더에서 기존 셸 파일을 실행합니다. 설치 파일은 패키지와 저장소를 변경하며, `train`은 기존 두 학습 명령을 순서대로 실행합니다.

Ch.2의 `telemetryAttribute.usda`는 내용이 Python입니다. `telemetry`는 메모리에 연습용 Pump를 만든 뒤 실행합니다. Ch.5의 `camera`는 BX200L v2를 참조해 연습용 Camera를 추가합니다. 직접 준비한 장면에서는 다음 경로가 있어야 합니다.

```bash
# /World/BX200L/link6/camera_mount/camera_rgb
./Ch.5/RUN.sh camera --stage "$HOME/my_camera.usda"
```

## Ch.8 수업 진행

[이틀 진행표](Ch.8/START_HERE.md)의 활동에 따라 아래 ID를 선택합니다. `d1p1`~`d1p6`, `d2p1`~`d2p8`과 `collab`은 **각 GUIDE 폴더 번호** 기준이며 가이드 본문을 터미널에 출력하고 시작 장면을 엽니다. 진행표와 GUIDE의 순서가 다를 수 있습니다.

| 활동 | 실행 방법 |
|---|---|
| UI, OpenUSD, 레이어 | `./Ch.8/RUN.sh cp01`, `part`, `assembly`, `review` |
| CAD 확인 및 변환 | `cad`, `14` |
| 2륜, 4륜, ROS 조종 | `./Ch.8/RUN.sh robot`, `./Ch.1/RUN.sh robot`, 별도 터미널에서 `./Ch.1/RUN.sh ros` |
| 차량 비교와 측정 | `./Ch.8/RUN.sh 17`에서 Play → 주행 → Pause → Practice의 17 버튼 |
| 낙하 시험 | `./Ch.8/RUN.sh drop`에서 Stop 상태로 15 설정 후 16 측정 |
| Nucleus | `d2p8`에서 Team 로컬 장면 확인 후 서버 로그인, 조별 복사 및 협업은 직접 진행 |
| Kit-CAE | `prepare-cae`로 예제 1·2 준비 후 `cae`로 [네 예제 안내](Ch.8/docs/KIT_CAE.md)를 표시하고 앱 시작. 각 파일 Import는 직접 진행 |
| CNC | `./Ch.8/RUN.sh cnc` 또는 실제 자동 검사 `./Ch.8/RUN.sh cnc --headless` |

Kit-CAE는 외부 앱과 샘플이 필요합니다. 앱 경로는 `KIT_CAE_SH`, 준비 데이터 경로는 `./Ch.8/RUN.sh prepare-cae --data "$HOME/Downloads/kit_cae_user_guide_data"`로 지정합니다.

### 번호 실습과 기본 장면

`cp01`~`cp11`은 [체크포인트](Ch.8/checkpoints/SCENES.md)만 엽니다. 두 자리 번호는 다음 스크립트에 연결됩니다. 원본에 12번은 없습니다.

| ID | 기본 장면 | 동작 |
|---|---|---|
| 00 | cp01 | 장면 경로 확인 |
| 01, 02 | cp02 | Prim 검사, 물리 적용 |
| 03, 04, 05 | cp03 | 속성 변경, 자동 실험, CSV 상태 재생 |
| 06 | cp03 | Practice의 04 버튼으로 시작하고 06으로 중단 |
| 07 | cp05 | wide 배치 전환 |
| 08 | cp03 | 물리 준비 조건 7개 점검 |
| 09, 10, 11 | cp07, cp08, cp09 | 배치, 다중 장비, 온도 분포 |
| 13 | cp04 | 편집 후 Practice의 13 버튼으로 Ch.8/outputs/team01_result.usda 저장 |
| 14 | 새 장면 | STEP 변환 |
| 15, 16, 18 | DropLab | 설정, 측정, Prim 순회 |
| 17 | Ch.1 Fleet_WASD | 일시 정지 후 측정 |

06·13·17은 같은 창에서 버튼을 눌러 실행합니다. 14와 함께 GUI 전용입니다. 나머지 번호는 시작 장면을 연 뒤 자동 실행합니다. 14를 제외한 번호 실습에서 `--stage`로 입력을 바꿀 수 있습니다.

```bash
./Ch.8/RUN.sh 08 --stage Ch.8/checkpoints/11_fault_collision.usda --headless
```

위 실습에서는 바닥 충돌이 꺼져 있어 CHECK가 나오는 것이 정상입니다. 이 경우 종료 코드 0은 스크립트가 끝났다는 뜻입니다.
