# NVIDIA Omniverse 교재 실습 예제

NVIDIA Omniverse 관련 교재의 실습 예제 코드와 실행 스크립트를 장별로 정리한 저장소입니다.
Isaac Sim, ROS 2, Omniverse Replicator, Isaac Lab을 활용한 예제를 포함합니다.

## 빠른 시작

저장소 루트에서 [통합 실행기](RUN.sh)에 장 번호와 실습 ID를 입력합니다. 각 장의 `RUN.sh`를 사용할 때는 장 번호를 생략합니다. 전체 114개 항목의 실행 방법과 준비 사항은 [실습 실행 안내](RUN.md)에서 확인하세요.

```bash
cd ~/NVIDIA-Omniverse-Books---Practice-Part
./RUN.sh --list          # 전체 실습 ID와 대상 파일
./Ch.8/RUN.sh --list     # Ch.8 실습 목록
./RUN.sh --check         # 실습을 시작하지 않고 파일 경로와 문법 검사
./RUN.sh 8 07            # ./Ch.8/RUN.sh 07 과 동일한 배치 변경 실습
```

Isaac Sim은 기본적으로 `~/isaacsim`에서 찾습니다. 다른 위치에 설치했다면 `ISAAC_SIM_PATH`를 `python.sh`가 있는 디렉터리로 지정하세요.

| 장 | 실행 예시 | 동작 |
|---|---|---|
| Ch.1 | `./Ch.1/RUN.sh fleet` | 차량 10대 비교 장면 열기 |
| Ch.2 | `./Ch.2/RUN.sh 04_variant` | OpenUSD Variant 예제 열기 |
| Ch.3 | `./Ch.3/RUN.sh lula` | BX200L 로봇과 LULA 위젯 열기 |
| Ch.4 | `./Ch.4/RUN.sh ros2` | ROS 2 그래프가 포함된 Dofbot 장면 열기 |
| Ch.5 | `./Ch.5/RUN.sh camera` | 연습용 카메라를 메모리에 추가하고 30 Hz로 설정 |
| Ch.6 | `./Ch.6/RUN.sh quick` | 합성 데이터 3프레임을 `~/_out_basic_writer_rand`에 저장 |
| Ch.7 | `./Ch.7/RUN.sh tasks` | 설치된 Isaac Lab의 태스크 목록 확인 |
| Ch.8 | `./Ch.8/RUN.sh cnc` | KRINFRA CNC Lab 실행 |

## 저장소 구성

```
Ch.1/   4륜 모바일 로봇과 차량 10대 비교 실습
Ch.2/   센서 모듈과 USD 구성 실습
Ch.3/   BX200L 로봇 CAD 및 USD 변환 실습
Ch.4/   Dofbot 및 TurtleBot3 로봇과 ROS 2 연동 실습
Ch.5/   Isaac Sim 센서 및 ROS 2 연동 실습
Ch.6/   Omniverse Replicator를 활용한 합성 데이터셋 생성 실습
Ch.7/   Isaac Lab 설치 및 강화학습(RL) 실습
Ch.8/   Omniverse 2일 기초 교육: CAD → USD 구조화 → 물리 → Python → Digital Twin
```

### Ch.1 — 모바일 로봇

[4륜 로봇 제작](Ch.1/ReadMe.md) · [10대 동시 주행과 마찰·무게중심 비교](Ch.1/Fleet.md)

### Ch.2 — 센서 모듈

`KukaArm1.usda`의 실제 defaultPrim은 `SensorModule`입니다.

### Ch.3 — BX200L 로봇 CAD 및 USD

| 파일 | 설명 |
| --- | --- |
| `BX200L-C001.stp` | BX200L 로봇의 STEP 형식 CAD 원본 파일 |
| `BX200L-C001.usd` | BX200L 로봇의 USD 장면 파일 |
| `BX200L-C_F-E.pdf` | BX200L 로봇 CAD 도면 참고 자료 |

### Ch.4 — 로봇 및 ROS 2 연동

| 파일 | 설명 |
| --- | --- |
| `dofbot.usd` | Dofbot 로봇 USD 장면 파일 |
| `turtiebot3.usd` | TurtleBot3 로봇 USD 장면 파일 |
| `dofbot_relay.sh` | `/isaac_dofbot/joint_states` 토픽을 `/dofbot/joint_command`로 중계하는 ROS 2 스크립트 |
| `dofbot_v2/dofbot.usd` | Dofbot v2 로봇 USD 장면 파일 |
| `dofbot_v2/dofbot_ros2.usd` | ROS 2 그래프가 포함된 Dofbot v2 USD 장면 파일 |
| `dofbot_v2/sublayers/` | 로봇 트리, 환경, 재질, 메시, ROS 2 그래프를 분리한 USD 서브레이어 |

### Ch.5 — 센서 및 ROS 2 연동

| 파일 | 설명 |
| --- | --- |
| `5.5.2.2. Camera Publish Rate.py` | 카메라 프림의 `tickRate`(발행 주기)를 설정하는 예제 |
| `5.5.5.4. Publish Joint Commands.sh` | `ros2 topic pub`으로 로봇 조인트 명령(`/joint_command`)을 발행하는 예제 |
| `5.6. Relay ROS2 Topic.sh` | `/isaac_dofbot/joint_states`를 `/dofbot/joint_command`로 중계 (`Ch.4/dofbot_relay.sh`와 동일) |

### Ch.6 — Replicator 합성 데이터셋 생성

| 파일 | 설명 |
| --- | --- |
| `6.5.1. Dataset Creation.py` | Omniverse Replicator로 RGB, 2D 바운딩 박스, 시맨틱 세그멘테이션을 포함한 합성 데이터셋을 생성하는 예제 (NumPy 2.4+ 호환 처리 포함) |
| `6.5.1_Dataset_Creation_compat.py` | 위 예제의 빠른 확인용 (3 프레임) |

### Ch.7 — Isaac Lab 설치 및 강화학습

| 파일 | 설명 |
| --- | --- |
| `7.4.1. Prepare uv, Isaac Lab Source.sh` | `uv` 설치 및 Isaac Lab 소스 클론 |
| `7.4.2. Install Python VE, Isaac Lab Package.sh` | Python 가상환경 구성 및 Isaac Lab 패키지 설치 |
| `7.4.3. Task List Check.sh` | 등록된 태스크 목록 확인 |
| `7.4.3. Verify Install - 1, 2.sh` | 설치 검증 스크립트 |
| `7.5.2. Smoke Test.sh` | 설치 상태 스모크 테스트 |
| `7.5.3. Headless.sh` | 화면 없이(Headless) 학습 실행 |
| `7.5.4. Play Result.sh` | 학습된 정책(policy)을 재생(play)하는 예제 |
| `7.5.5. Evaluate Result.sh` | 학습 결과를 평가하는 예제 |
| `7.7.1. Dofbot Ready.sh` | `~/dofbot_rl` 저장소 준비 (Isaac Lab 3.1.0용 Commit `a91e937` 고정, 교재의 `bc558b5`는 3.0용) |
| `7.7.2. Dofbot RL.sh` | Dofbot Pick–Place reach Stage 학습 실행 (`rsl_rl`, 200 Iteration) |
| `7.7.3. Dofbot Play.sh` | `~/dofbot_rl/train_result`에 포함된 학습 완료 정책 재생 |
| `tensorboard.sh` | Isaac Lab 로그와 `~/dofbot_rl/train_result`를 TensorBoard로 확인 |

각 장 폴더에는 실습 실행 결과를 확인할 수 있는 스크린샷(`.png`)이 함께 포함되어 있습니다.

### Ch.8 — Omniverse 2일 기초 교육

[이틀 진행표](Ch.8/START_HERE.md)에서 Day 1의 CAD·2륜 조립과 Day 2의 물리·Python·Kit-CAE·Nucleus 실습을 진행합니다.

두 자리 실습 ID를 입력하면 실행기가 [실습별 기본 장면](RUN.md#번호-실습과-기본-장면)을 열고 해당 Python 코드를 실행합니다. `cp`로 시작하는 ID는 체크포인트만 엽니다.

```bash
./Ch.8/RUN.sh cp02             # 02_structured.usda 열기
./Ch.8/RUN.sh 07               # 05_layout_variants.usda에서 wide 배치로 전환
./Ch.8/RUN.sh 08 --headless    # 03_physics.usda에서 물리 준비 조건 검사
./Ch.8/RUN.sh drop             # Practice 창에서 15번 설정 후 16번 낙하 측정
./Ch.8/RUN.sh cnc --headless   # CNC 시나리오 실행 후 CNC PASS 확인
```

06번 중단, 13번 저장, 17번 주행 기록은 **Practice** 창에서 버튼을 눌러 실행합니다. `--headless`는 창 없이 실습을 실제로 실행하므로 결과 파일이 생성될 수 있습니다.

## 실행 환경

- **NVIDIA Isaac Sim** / **Isaac Lab**
- **ROS 2** (Ch.4~Ch.5 로봇 연동 및 조인트 명령 예제)
- Python 3.x, `uv` 패키지 매니저 (Ch.7 설치 스크립트 기준)
- CUDA 지원 GPU (RL 학습 실습)

교재의 절 번호가 붙은 기존 스크립트도 직접 실행할 수 있습니다. 설치와 학습은 교재에서 안내하는 순서대로 진행하세요.
