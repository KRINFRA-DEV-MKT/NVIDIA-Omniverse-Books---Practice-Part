# BX200L ver2와 Lula Test Widget 연결하기

[로봇 USD](../BX200L-C001_ver2.usd)를 Isaac Sim에서 열고, 아래 두 파일을 Lula Test Widget에 함께 지정합니다. USD가 로봇의 외형과 물리 시뮬레이션을 담당하고 LULA가 관절각과 말단 자세를 계산합니다. USD만 열면 LULA 설정은 자동으로 로드되지 않습니다.

## 실행 순서

1. **Window → Extensions**에서 `isaacsim.robot_motion.lula_test_widget`을 활성화합니다. 테스트한 Isaac Sim 6.2.0 RC에서는 이 확장이 `extsDeprecated`에 있습니다.
2. 로봇 USD를 단독으로 열고 **Play**를 누릅니다. **Lula Test Widget**에서 Articulation으로 `/World`를 선택합니다.
3. **Robot Description YAML**에 [BX200L_C001_ver2_robot_descriptor.yaml](BX200L_C001_ver2_robot_descriptor.yaml), **Robot URDF**에 [BX200L_C001_ver2.urdf](BX200L_C001_ver2.urdf)를 지정하고 **Load**를 누릅니다.
4. **End Effector Frame**에서 `link6`을 선택합니다. **Visualize End Effector Pose**로 기준점을 확인하고 위치 목표를 조금씩 옮겨 봅니다. 별도 공구가 있다면 공구 끝까지의 변환을 추가해야 합니다.

URDF는 기구학 전용입니다. 원본에 없는 OBJ 경로를 제거했으므로 URDF만 가져오면 로봇 형상이 나타나지 않습니다. 이 폴더에는 RMPflow 정책 설정이 포함되지 않습니다.

## 원본과 달라진 점

SooYoun Bae, KRINFRA의 Kawasaki_BX200L_LULA 설정을 바탕으로 수정했습니다. 원본의 [MIT 라이선스](LICENSE)를 함께 보존했습니다.

| 항목 | 원본 설정 | ver2용 설정 |
|---|---|---|
| joint6의 link5 기준 Y 위치 | 0.201 m | 0.225 m |
| JT5 각도 범위 | ±120° | ±125° |
| JT3 최대 속도 | YAML 1.57 rad/s | USD와 같은 100°/s, 약 1.7453 rad/s |
| effort | 모든 축 10,000,000 | USD Drive의 축별 최대 토크 추정값 |
| 충돌 구체 | 55개 | 309개 |

관절 순서는 joint1~joint6, 기반 링크는 link0입니다. 모든 관절각이 0일 때 link0 기준 link6 위치는 (0, 1.675, 1.920) m입니다. URDF와 YAML은 rad, USD의 각도 필드는 °입니다. 가속도와 저크 제한은 기존 설정을 유지한 시뮬레이션 값입니다.

충돌 구체는 link6 기준점 변경을 반영하고 각 링크의 충돌 메시 정점, 삼각형 중심과 변 중점 중 기존 구체 밖에 있는 부분을 보완했습니다. 구체는 근사 형상이므로 주변 물체와의 충돌이나 경로 안전을 보증하지 않습니다. PhysX Collider는 그대로 유지됩니다.

## 검증 범위

Isaac Sim 6.2.0 RC에서 LULA API로 설정을 로드하고 충돌 구체 309개를 확인했습니다. 역기구학으로 구한 관절각을 USD Drive에 명령한 뒤 세 자세에서 각각 60 Hz로 120스텝을 실행했습니다.

- **기구학 일치도** — 실제 관절각을 LULA에 입력해 계산한 말단 위치와 USD link6 위치의 차이는 최대 약 0.0012 mm였습니다.
- **목표 추종** — 목표 관절각과 실제 정착 관절각이 달라서 무부하 말단 위치 오차는 약 5.4~9.3 mm였습니다. 정밀 작업에는 중력 보상과 제어기 검증이 추가로 필요합니다.

검증은 헤드리스 API로 진행했습니다. 위젯의 직접 조작, 장애물 회피 경로, 실기 제어는 검증 범위에 포함되지 않습니다.
