# Ch.1 | Isaac Sim에서 4륜 모바일 로봇 만들기

[추가 실습 · 같은 WASD 입력으로 10대의 마찰과 무게중심 비교](Fleet.md)

이 실습에서는 차체 한 개와 바퀴 네 개를 조립하고, 키보드와 ROS 2로 같은 로봇을 운전합니다. 마지막에는 **W와 A를 함께 누르면 왜 오른쪽 바퀴가 더 빨리 도는지** 직접 계산하고, 같은 동작을 ROS 2 메시지로 재현합니다.

- **완성본으로 시작하기** — 1절에서 키보드로 주행한 뒤 6절에서 ROS 2로 전환합니다.
- **직접 만들기** — 2~5절에서 형상, 물리, 관절과 키보드 그래프를 만들고 6절에서 ROS 2 그래프를 추가합니다.

실습을 확인한 환경은 Ubuntu 24.04, Isaac Sim 6.2.0 RC, ROS 2 Jazzy입니다. 참고한 NVIDIA 문서는 6.3.0 기준이라 메뉴 이름과 위치가 다를 수 있습니다.

## 1. 완성본으로 첫 주행하기

1. 터미널에서 `~/isaacsim/isaac-sim.sh`를 실행합니다. 설치 위치가 다르면 해당 경로를 사용합니다.
2. **File → Open**에서 [Robot.usda](Robot.usda)를 엽니다. 폴더를 복사할 때는 `Sublayers`도 함께 복사합니다.
3. Stage에서 `/World/Robot`을 선택하고 **Property → Variants → controlMode**가 `WASD`인지 확인합니다.
4. 뷰포트에서 로봇을 선택한 상태로 **F**를 눌러 화면에 맞춥니다. 차체 앞쪽의 흰색 띠가 전진 방향입니다.
5. **Play**를 누르고 뷰포트에 포커스를 둡니다. 마우스 오른쪽 버튼을 놓은 채 W를 짧게 누릅니다.

| 입력 | 예상 동작 |
|---|---|
| W / S | 전진 / 후진 |
| A / D | 제자리 좌회전 / 우회전 |
| W + A / W + D | 전진하며 좌회전 / 우회전 |
| 모든 키 놓기 | 속도 명령이 0이 되고 감속 후 정지 |

바퀴 바깥쪽의 흰 표시가 회전하는지 관찰합니다. **Stop**을 누른 뒤 다음 단계로 넘어갑니다.

## 2. USD 레이어로 역할 나누기

[Robot.usda](Robot.usda)는 여러 파일에 기록된 정보를 하나의 장면으로 합치는 루트 레이어입니다. 예를 들어 `Base.usda`에서 만든 바퀴에 `Physics.usda`가 질량을 부여합니다. 두 파일이 같은 경로의 바퀴를 가리키므로 바퀴가 중복 생성되지 않습니다.

| 파일 | 담당 내용 |
|---|---|
| [Robot.usda](Robot.usda) | 단위, 위쪽 축, 서브레이어 순서, 제어 모드 |
| [Sublayers/Base.usda](Sublayers/Base.usda) | 차체, 바퀴, 바닥, 차선, 조명 |
| [Sublayers/Material.usda](Sublayers/Material.usda) | 색상, 금속성, 거칠기와 재질 연결 |
| [Sublayers/Physics.usda](Sublayers/Physics.usda) | 중력, 충돌, 마찰, 질량, 회전 관절 |
| [Sublayers/Graph.usda](Sublayers/Graph.usda) | 키보드 입력 그래프 `/World/Robot/Drive` |
| [Sublayers/ROS2.usda](Sublayers/ROS2.usda) | ROS 2 구독 그래프 `/World/Robot/ROS2Drive` |
| [ROS_CONTROL.sh](ROS_CONTROL.sh) | Robot Steering 설치 및 실행 |

**직접 만들 때**는 별도 실습 폴더에 새 Stage를 `Robot.usda`로 저장합니다. Layers 창에서 `Sublayers` 폴더에 위 다섯 서브레이어를 만들고 다음 순서로 배치합니다. 같은 속성에 여러 값이 있으면 목록에서 위쪽 레이어의 값이 우선합니다.

```usda
#usda 1.0
(
    defaultPrim = "World"
    kilogramsPerUnit = 1
    metersPerUnit = 1
    subLayers = [
        @Sublayers/Graph.usda@,
        @Sublayers/ROS2.usda@,
        @Sublayers/Physics.usda@,
        @Sublayers/Material.usda@,
        @Sublayers/Base.usda@
    ]
    upAxis = "Z"
)
```

각 단계에서 Layers 창의 **Edit Target**을 해당 파일로 지정합니다. 편집한 레이어를 모두 저장하고, 다시 열 때는 루트 파일을 선택합니다.

## 3. 차체와 바퀴 조립하기

### 3.1 형상 만들기

`Base.usda`를 편집합니다. 길이 단위는 m이며 로봇 기준 **+X는 앞, +Y는 왼쪽, +Z는 위**입니다.

1. `/World`와 그 아래 `Robot`을 Xform으로 만듭니다. 두 Xform의 위치와 회전은 0으로 둡니다.
2. `Robot` 아래에 `body` Xform을 만들고 위치를 `(0, 0, 0.505)`로 설정합니다. 그 안에 Cube를 만들고 Size를 1, Scale을 `(2, 1, 0.5)`로 지정합니다.
3. 다음 표대로 바퀴 Xform 네 개를 **body와 같은 계층**에 만듭니다. 바퀴마다 자식 Cylinder를 만들고 이름을 `tire`로 지정합니다. 중심은 로컬 원점이고 Axis는 Y, Radius는 0.5, Height는 0.42입니다.
4. `/World/Ground`에 Size 1인 Cube를 만듭니다. 위치를 `(0, 0, -0.1)`, Scale을 `(200, 200, 0.2)`로 지정하면 윗면이 Z = 0에 놓입니다.

| 바퀴 Xform | 위치 (X, Y, Z) | 관절의 Local Pos 0 |
|---|---|---|
| `wheel_front_left` | (0.72, 0.86, 0.505) | (0.72, 0.86, 0) |
| `wheel_front_right` | (0.72, −0.86, 0.505) | (0.72, −0.86, 0) |
| `wheel_rear_left` | (−0.72, 0.86, 0.505) | (−0.72, 0.86, 0) |
| `wheel_rear_right` | (−0.72, −0.86, 0.505) | (−0.72, −0.86, 0) |

바퀴 중심의 높이에서 반지름을 빼면 바닥과의 초기 간격은 0.005 m입니다. 실습 파일은 Cylinder의 축을 직접 Y로 지정했으므로 Xform에 90° 회전을 추가하지 않습니다.

### 3.2 외관과 회전 표시 만들기

각 바퀴 안에 Y축 Cylinder인 `hub`와 작은 Cube인 `marker`를 추가합니다. 왼쪽 바퀴의 마커 위치는 `(0, 0.245, 0.17)`, 오른쪽은 `(0, -0.245, 0.17)`입니다. Size 1, Scale `(0.065, 0.015, 0.22)`를 사용합니다. 마커를 바퀴의 자식으로 두면 회전할 때 함께 움직입니다.

`Material.usda`에서 UsdPreviewSurface 재질을 만들고 차체에 Orange, 타이어에 Rubber, 허브에 Steel, 마커와 차체 앞쪽의 `nose`에 White를 연결합니다. 타이어의 접지력은 다음 절의 물리 재질에서 설정합니다.

## 4. 물리와 회전 관절 설정하기

`Physics.usda`를 편집합니다. **Physics Scene**을 추가하고 중력 방향을 `(0, 0, -1)`, 크기를 9.81 m/s²로 설정합니다.

| 대상 | 추가할 속성 |
|---|---|
| `/World/Ground` | 고정 바닥용 Collider, 마찰계수 0.60 |
| `/World/Robot` | Articulation Root |
| `body` | Rigid Body, Mass 12 kg |
| `body/Cube` | Collider, 마찰계수 0.40 |
| 각 바퀴 Xform | Rigid Body, Mass 3 kg |
| 각 바퀴의 `contact` | 반지름 0.5 m인 Sphere와 Collider, 마찰계수 0.65 |

바퀴마다 로컬 원점에 `contact`를 만들고 Visibility를 Invisible로 설정합니다. 실제 접촉 계산은 이 구가 담당합니다. 보이는 `tire`에는 Collider를 추가하지 않습니다. 이 실습에서는 원통 충돌체로 주행할 때 발생한 차체 흔들림을 줄이기 위해 구형으로 단순화했습니다. 각 물리 재질은 정지 마찰과 동적 마찰을 표의 값으로 맞추고 반발계수는 0으로 둡니다.

### 바퀴 한 개를 연결한 뒤 네 개로 확장하기

1. `/World/Robot/Joints` 아래에 **Revolute Joint**를 만들고 `wheel_front_left_joint`로 이름을 지정합니다.
2. Body 0에 `/World/Robot/body`, Body 1에 `/World/Robot/wheel_front_left`를 지정합니다.
3. Axis를 Y로, Local Pos 0을 `(0.72, 0.86, 0)`으로, Local Pos 1을 `(0, 0, 0)`으로 설정합니다. 두 위치는 각각 차체와 바퀴에서 바라본 **같은 회전 중심**입니다.
4. **Angular Drive**를 추가합니다. Type은 `force`, Stiffness는 0, Damping은 10000, Max Force는 35, Target Velocity는 0입니다. 목표 속도는 그래프가 공급합니다.
5. 나머지 관절은 바퀴 이름에 `_joint`를 붙입니다. 각 관절의 Body 1과 Local Pos 0을 3절 표에 맞춰 변경합니다.

**확인** — 그래프 연결 전에 Play를 누르면 로봇이 바닥에 내려앉고 바퀴가 차체에 붙어 있어야 합니다. 바퀴가 튀면 두 관절 기준점과 중복 Collider를 확인합니다.

## 5. WASD Action Graph 만들기

### 5.1 두 개의 속도 명령으로 네 바퀴 구동하기

`Graph.usda`에서 Action Graph를 만들고 경로를 `/World/Robot/Drive`로 지정합니다. 완성본을 살펴볼 때는 Action Graph 편집기에서 이 경로를 엽니다.

이 로봇은 왼쪽과 오른쪽 바퀴의 속도 차이로 방향을 바꾸는 **4륜 스키드 스티어** 방식입니다. Differential Controller는 왼쪽과 오른쪽 순서로 두 값을 출력합니다. 앞축과 뒤축이 이 배열을 각각 받습니다.

```text
                                     ┌─ Front → 앞 왼쪽, 앞 오른쪽
선속도, 각속도 → Differential Controller ┤
                                     └─ Rear  → 뒤 왼쪽, 뒤 오른쪽
```

| 그래프 이름 | 노드 종류 | 설정 |
|---|---|---|
| `Tick` | On Playback Tick | 재생 중 실행 신호 발생 |
| `DifferentialController` | Differential Controller | wheelRadius = 0.5, wheelDistance = 1.72 |
| `Front` | Articulation Controller | jointNames = [`wheel_front_left_joint`, `wheel_front_right_joint`] |
| `Rear` | Articulation Controller | jointNames = [`wheel_rear_left_joint`, `wheel_rear_right_joint`] |

두 Articulation Controller의 `targetPrim`을 모두 `/World/Robot`으로 설정합니다. 다음 표의 한 출력을 여러 입력에 연결할 때는 각 입력까지 선을 하나씩 연결합니다.

| 출력 포트 | 입력 포트 |
|---|---|
| `Tick.tick` | `DifferentialController.execIn`, `Front.execIn`, `Rear.execIn` |
| `DifferentialController.velocityCommand` | `Front.velocityCommand`, `Rear.velocityCommand` |

**왜 wheelDistance가 1.72일까요?** 좌우 바퀴 중심의 Y 좌표 차이는 0.86 − (−0.86) = 1.72 m입니다. 앞뒤 간격 1.44 m는 이 계산에 쓰지 않습니다.

### 5.2 키 입력을 속도로 변환하기

1. **Read Keyboard State** 노드 네 개를 만들고 Key에 W, S, A, D를 각각 입력합니다.
2. 각 노드의 `isPressed`를 **To Double**의 `value`에 연결합니다. 눌린 키는 1, 놓은 키는 0이 됩니다.
3. 다음 표에 따라 **Subtract**, **Constant Double**, **Multiply**를 두 개씩 추가합니다. 각 Subtract에서 입력 순서는 `a − b`입니다.

| 연결 단계 | 전진·후진 | 좌회전·우회전 |
|---|---|---|
| Subtract의 a, b | `DoubleW.converted`, `DoubleS.converted` | `DoubleA.converted`, `DoubleD.converted` |
| Multiply의 a | `Linear.difference` | `Angular.difference` |
| Multiply의 b | `LinearScale.inputs:value` = 1.0 | `AngularScale.inputs:value` = 1.0 |
| Multiply의 product | `LinearSpeed` → `DifferentialController.linearVelocity` | `AngularSpeed` → `DifferentialController.angularVelocity` |

두 Scale 값을 조절하면 각각 전진 속도와 회전 속도가 변합니다. W와 S를 동시에 누르면 1 − 1 = 0이므로 전진 명령이 사라집니다.

### 5.3 계산으로 확인하기

선속도 v(m/s), 회전 각속도 ω(rad/s), 바퀴 반지름 r, 좌우 간격 L을 사용하면 목표 바퀴 각속도는 다음과 같습니다.

```text
왼쪽 = (v − ω × L/2) / r
오른쪽 = (v + ω × L/2) / r
```

| 입력 | v | ω | 왼쪽 목표 (rad/s) | 오른쪽 목표 (rad/s) |
|---|---:|---:|---:|---:|
| W | 1 | 0 | 2.00 | 2.00 |
| A | 0 | 1 | −1.72 | 1.72 |
| W + A | 1 | 1 | 0.28 | 3.72 |
| W + D | 1 | −1 | 3.72 | 0.28 |

W + A에서는 오른쪽 바퀴가 더 멀리 이동하므로 차체가 왼쪽으로 돕니다. 실제 회전각은 네 바퀴가 바닥에서 옆으로 미끄러지는 정도에 따라 달라집니다.

## 6. ROS 2로 같은 로봇 운전하기

### 6.1 ROS 2 그래프 연결하기

`ROS2.usda`에 `/World/Robot/ROS2Drive`를 만듭니다. 5절의 Tick, Differential Controller, Front, Rear 설정을 그대로 사용하고 아래 표대로 배선합니다. **ROS 2 Subscribe Twist** 노드 이름은 `Twist`, **Break Vector 3** 두 개의 이름은 `Linear`, `Angular`로 지정합니다.

- Topic Name은 `/cmd_vel`, Queue Size는 1입니다.
- 메시지 형식은 `geometry_msgs/msg/Twist`입니다. 전진 속도는 `linear.x`, 수직축 주위 회전 속도는 `angular.z`를 사용합니다.

| 출력 포트 | 입력 포트 |
|---|---|
| `Tick.tick` | `Twist.execIn`, `Front.execIn`, `Rear.execIn` |
| `Twist.execOut` | `DifferentialController.execIn` |
| `Twist.linearVelocity` | `Linear.tuple` |
| `Linear.x` | `DifferentialController.linearVelocity` |
| `Twist.angularVelocity` | `Angular.tuple` |
| `Angular.z` | `DifferentialController.angularVelocity` |
| `DifferentialController.velocityCommand` | `Front.velocityCommand`, `Rear.velocityCommand` |

여기서는 새 메시지가 도착할 때 `Twist.execOut`이 Differential Controller를 실행합니다. 기존 키보드 그래프의 `Tick.tick → DifferentialController.execIn` 연결은 이 그래프에서 제외합니다.

### 6.2 한 번에 한 그래프만 활성화하기

[Robot.usda](Robot.usda)의 `/World/Robot`에 `controlMode`라는 USD Variant Set을 두었습니다. 두 서브레이어를 모두 불러오되 선택한 모드에 따라 반대편 그래프의 `active`를 `false`로 설정합니다. 직접 제작한다면 루트 파일의 헤더 아래에 완성본의 `over "World"` 블록을 복사하면 같은 선택 항목이 생깁니다.

| controlMode | 실행되는 그래프 | 비활성화되는 그래프 |
|---|---|---|
| `WASD` (기본) | Drive | ROS2Drive |
| `ROS2` | ROS2Drive | Drive |

1. **Stop**을 누르고 **Window → Extensions**에서 `isaacsim.ros2.bridge`를 활성화합니다. ROS 2 노드가 보이지 않으면 `isaacsim.ros2.nodes`도 확인합니다.
2. `/World/Robot`을 선택하고 **Property → Variants → controlMode → ROS2**를 선택합니다.
3. Stage에서 `ROS2Drive`가 활성화되었는지 확인한 후 **Play**를 누릅니다.

### 6.3 Robot Steering으로 조작하기

저장소 최상위 폴더에서 터미널을 열고 실행합니다.

```bash
cd Ch.1
bash ROS_CONTROL.sh
```

스크립트가 `/opt/ros/jazzy/setup.bash`를 불러옵니다. 패키지가 없으면 아래 설치 명령을 실행하며 이때 sudo 비밀번호가 필요합니다. 이미 설치되어 있으면 바로 GUI를 실행합니다.

```bash
# 스크립트가 수행하는 작업을 직접 실행할 때 사용합니다.
source /opt/ros/jazzy/setup.bash
sudo apt-get update
sudo apt-get install -y ros-jazzy-rqt-robot-steering
ros2 run rqt_robot_steering rqt_robot_steering
```

1. 토픽을 `/cmd_vel`로 입력하고 **stamped 체크를 해제**합니다.
2. 선속도를 0.3 m/s로 올려 전진을 확인합니다. 각속도를 양수로 바꾸고 왼쪽으로 도는지 관찰합니다.
3. **Stop**으로 두 속도를 0으로 되돌린 뒤 GUI를 닫습니다.

> **정지 명령을 꼭 보내세요.** 이 그래프에는 통신이 끊겼을 때 자동으로 멈추는 타이머가 없습니다. 발행 프로그램만 종료하면 마지막 속도가 유지될 수 있습니다. 제어가 어려울 때는 Isaac Sim의 Stop을 누릅니다.

### 6.4 터미널에서 메시지 확인하기

새 터미널마다 ROS 환경을 불러옵니다. 여러 교육생이 같은 네트워크를 쓴다면 조별로 서로 다른 `ROS_DOMAIN_ID`를 정하고 Isaac Sim과 각 조의 터미널에 같은 값을 설정한 뒤 실행합니다.

```bash
source /opt/ros/jazzy/setup.bash
ros2 topic info /cmd_vel --verbose
ros2 topic echo /cmd_vel
```

GUI 슬라이더를 움직이며 `linear.x`와 `angular.z`가 변하는지 확인합니다. **Ctrl+C**로 관찰을 끝냅니다. GUI에서 정지 후 창을 닫고 다음 명령으로 짧은 좌회전을 실습합니다. 같은 토픽에 여러 발행자가 동시에 명령을 보내지 않도록 합니다.

```bash
ros2 topic pub --once /cmd_vel geometry_msgs/msg/Twist \
  '{linear: {x: 0.3}, angular: {z: 0.5}}'
sleep 2
ros2 topic pub --once /cmd_vel geometry_msgs/msg/Twist '{}'
```

## 7. 실습 점검표

| 증상 | 먼저 확인할 내용 |
|---|---|
| 장면에 로봇이 보이지 않음 | 루트 `Robot.usda`를 열었는지, 상대 경로에 다섯 서브레이어가 있는지 확인합니다. |
| 바퀴가 분리되거나 차체가 튐 | Body 0과 Body 1, Local Pos 0의 부호, 바퀴의 중복 충돌체를 확인합니다. |
| W를 눌렀는데 회전함 | 네 관절의 Y축 방향과 Front·Rear의 좌우 관절 순서를 확인합니다. |
| 키 입력이 반영되지 않음 | WASD 모드, Play 상태, 뷰포트 포커스와 마우스 오른쪽 버튼 상태를 확인합니다. |
| ROS 2 구독자 수가 0 | ROS2 모드, Bridge, Play 상태와 양쪽의 ROS_DOMAIN_ID를 확인합니다. |
| 토픽은 보이지만 움직이지 않음 | `Twist` 형식과 stamped 체크 해제 여부, 토픽 이름, 다른 발행자의 개입을 확인합니다. |

**마무리 과제** — `LinearScale`만 0.5로 바꾼 뒤 W + A를 누르면 왼쪽 바퀴는 어느 방향으로 돌까요? 5절의 식으로 계산한 뒤, ROS 2에서도 `linear.x = 0.5`, `angular.z = 1.0`을 보내 비교합니다. 왼쪽 목표값은 −0.72 rad/s, 오른쪽은 2.72 rad/s입니다.

## 참고 자료

- NVIDIA [Assemble a Simple Robot](https://docs.isaacsim.omniverse.nvidia.com/6.3.0/robot_setup_tutorials/tutorial_intro_assemble_robot.html) — 기본 도형, 충돌체와 재질 실습
- NVIDIA [Articulate a Basic Robot](https://docs.isaacsim.omniverse.nvidia.com/6.3.0/robot_setup_tutorials/tutorial_gui_simple_robot.html) — 회전 관절, 드라이브와 Articulation 실습

이 장에서는 위 튜토리얼의 2륜 예제를 4륜으로 확장하고, 키보드와 ROS 2 입력을 선택할 수 있도록 구성했습니다.
