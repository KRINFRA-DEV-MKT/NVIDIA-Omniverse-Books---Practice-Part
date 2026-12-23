# 물리 실험 상세 · 관찰에서 실험으로

[2일차 진행표](DAY2.md)의 보충 자료입니다. 아래 분 단위 활동은 시간이 충분할 때 선택합니다.

첫 질문은 **“5배 무거운 구가 먼저 닿을까요? 먼저 닿지 않는다면 무엇이 5배가 될까요?”** 입니다. 조별로 한 명은 조건을 조정하고 한 명은 예측값과 실측값을 기록합니다. 두 번째 실험에서 역할을 바꿉니다.

## 수업 전 준비

- [2륜 완성본](../shared/assets/two_wheel/Robot.usda), [단일 차량](../../Ch.1/Robot.usda), [차량 10대](../../Ch.1/Fleet_WASD.usda), [낙하 시험기](../impact_lab/DropLab.usda)를 순서대로 열어 봅니다. 10대는 Overview, 낙하 시험기는 Overview 카메라를 선택합니다. 각 장면을 따로 엽니다.
- [Part 7 준비](../cae/README.md)에 따라 각 PC에서 준비 스크립트를 한 번 실행합니다. Kit-CAE는 점심시간에 시작합니다. 다른 앱과 동시 사용이 어려우면 강사 PC만 Kit-CAE로 진행하고 학생은 오프라인 USD를 사용합니다.
- Nucleus는 팀별 폴더의 읽기·쓰기 권한만 확인합니다. 계정 생성은 수업에서 제외합니다.

## 오전과 연결

| 시간 | 교육생이 할 일 | 보이는 결과 |
|---|---|---|
| 09:30~10:05 | 1일차에 만든 2륜 모델에서 차축 피벗과 무게중심을 구분합니다. Ch.1의 4륜 모델과 비교합니다. | 2점 지지와 4점 지지, 바퀴 중심 간 거리 1.72 m |
| 10:05~11:00 | Ch.1의 body와 tire, contact를 선택하고 Collider 표시를 켭니다. Ch.2의 KukaArm1.usda를 열어 실제 루트인 SensorModule과 Body, Sensor를 찾고 단위 메타데이터가 명시되었는지 확인합니다. | 눈에 보이는 형상과 충돌 형상을 따로 설명 |
| 11:15~11:50 | Ch.3 원본과 ver2에서 link2의 질량·관성 및 joint2의 Drive를 비교합니다. | 자세를 유지하는 원인과 추정 게인의 한계 |
| 11:50~12:30 | 1일차 CAD Import 결과를 다시 씁니다. Measure로 축과 크기를 대조하고 Visuals, Colliders, Joints의 계층을 정리합니다. | CAD 조립 트리와 물리 링크의 관계를 표시한 한 장 |

## Part 5 · 조건 설정 심화

**10분** · [차량 10대](../../Ch.1/Fleet.md)에서 W 1.5초, 별도 실행으로 A 1.5초를 시험합니다. 같은 번호끼리 COM, 같은 문자끼리 마찰을 비교합니다. Pause 후 [17번](../scripts/17_fleet_snapshot.py)을 실행해 CSV 한 행을 읽습니다.

**10분** · [DropLab](../impact_lab/DropLab.usda)을 엽니다. 1일차 Measure로 받침 윗면부터 구의 아랫면까지 재고, Script Editor에서 아래 코드를 실행합니다. 구 중심 높이를 그대로 낙하 거리로 사용하면 왜 0.55 m가 더해질까요?

```python
import omni.usd
stage = omni.usd.get_context().get_stage()
ball = stage.GetPrimAtPath("/World/B/Ball")
print(ball.GetPath(), ball.GetAttribute("physics:mass").Get())
print(ball.GetAttribute("xformOp:translate").Get()[2] - 0.43 - 0.12)
```

**20분** · Stop에서 [15번](../scripts/15_drop_setup.py)을 실행합니다. B 질량만 5→3 kg으로 바꿔 Console과 Property를 대조합니다. C 높이를 1.6→1.2 m로 바꿔 구와 주황 포인터가 함께 이동하는지 봅니다. 파일을 저장하지 않고 기본 숫자로 돌려 재실행합니다. 세션 편집은 닫았다 다시 열어도 초기화됩니다.

## Part 6 · 자동 측정 심화

![시험기 A B C D](../impact_lab/preview.png)

| 시험기 | 간격 h | 질량 | 반발계수 e | 비교 질문 |
|---|---:|---:|---:|---|
| A | 0.8 m | 1 kg | 0.15 | 기준값은 얼마인가? |
| B | 0.8 m | 5 kg | 0.15 | A와 낙하 시간은 같은데 에너지는 왜 다른가? |
| C | 1.6 m | 1 kg | 0.15 | 높이가 2배면 시간도 2배인가? |
| D | 0.8 m | 1 kg | 0.80 | 충돌 전과 후 중 언제 차이가 나타나는가? |

1. **10분 · 예측**. 공기저항이 없고 정지 상태에서 출발한다고 두고 t = √(2h/g), v = √(2gh), E = mgh를 씁니다. 고정 평면의 이상적 반등 높이는 e²h입니다. g = 9.81 m/s²입니다.
2. **10분 · 자동 측정**. Stop에서 [16번](../scripts/16_drop_measure.py) 전체를 실행합니다. 자동으로 Play하고 약 1.55초의 물리 시간을 기록한 뒤 Stop합니다. `Ch.CBNU/outputs/drop_날짜_시각/`의 `gap.svg`를 브라우저로 열고 `summary.csv`, `history.csv`를 확인합니다. 중단은 [06번](../scripts/06_stop_tasks.py)을 사용합니다.
3. **15분 · 조건 설계**. C의 조건을 (0.4, 2.0, 0.15)로 바꿔 A와 위치에너지를 맞춥니다. 15번 → 16번 순으로 실행합니다. C의 예상 시간은 약 0.286초입니다. 두 구의 충돌 직전 속도와 운동량은 각각 같을까요?
4. **10분 · 토의**. 측정값은 PhysX 강체 위치로부터 얻은 이산 표본입니다. 첫 국소 최저점은 충돌 시각의 근사입니다. 작은 음의 간격은 수치 접촉의 침투량일 수 있습니다. 장식용 센서에서 읽은 값이나 소성변형량으로 해석하지 않습니다. 힘의 시간 이력 없이 최대 충격력을 단정할 수 없습니다.
5. **5분 · 제출**. 기준 실험과 변경 실험의 그래프, 단위, 한 줄 결론을 제출합니다. 문제 발생 시 [샘플 결과](../impact_lab/reference/summary.csv)와 [그래프](../impact_lab/reference/gap.svg)를 사용합니다.

![기준 실험의 표면 간격](../impact_lab/reference/gap.svg)

**강사용 기준값** · Isaac Sim 6.2 RC, 240 Hz 설정에서 A와 B는 0.404초, C는 0.571초에 첫 최저점에 도달했습니다. A·B의 이론 에너지는 각각 7.85 J와 39.24 J입니다. A와 D의 첫 반등 높이는 약 0.017 m와 0.509 m였습니다. A와 B 곡선이 겹치는 것이 정상입니다.

자동 측정 후 [CNC 실습](../exts/cbnu.cnc/README.md)으로 이동합니다.
