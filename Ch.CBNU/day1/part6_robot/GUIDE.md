# Day 1 Part 6 · 바퀴 한 개를 두 번 조립하기

15:15~16:45 제작과 검토, 16:45~17:00 Q&A. 이 단계에서는 형상과 회전 중심을 확인합니다. 내일 물리 실습 전까지는 Play 없이 작업합니다.

1. **15분** · CAD에서 익힌 Measure와 Pivot을 적용합니다. 새 Stage에 Z-up, 1 m/unit을 지정합니다. `/Wheel` Xform을 defaultPrim으로 만들고 Y축 Cylinder로 Tire(반지름 0.5 m, 폭 0.42 m)와 Hub(0.32 m, 0.44 m)를 원점에 겹쳐 배치합니다. 허브 바깥에 눈에 띄는 작은 흰 표식을 붙입니다. `Wheel.usda`로 저장합니다.
2. **25분** · 같은 단위의 새 Stage에서 `/Robot/body` 위치를 (0, 0, 0.505)로 설정합니다. 자식 Cube의 Size는 1, Scale은 (2, 1, 0.5)입니다. 앞면(+X)에 흰 띠, 중심에 Y축 방향의 반지름 0.105 m, 길이 1.52 m인 차축을 추가합니다.
3. **25분** · `/Robot/wheel_left`, `/Robot/wheel_right`에 같은 Wheel 파일을 Reference합니다. 위치는 각각 (0, 0.86, 0.505), (0, −0.86, 0.505)입니다. `body`와 형제 관계입니다. 두 바퀴의 중심 간 거리를 실측하고, Section으로 차축 끝과 허브가 겹치는지 확인합니다.
4. **15분** · 왼쪽 바퀴 Xform의 Rotate Y를 90°로 바꿉니다. 흰 표식은 이동하고 바퀴 중심은 고정되는지 확인한 후 0으로 복원합니다. Pivot과 Revolute Joint의 역할을 한 문장씩 적습니다.
5. **10분** · `/Robot`을 defaultPrim으로 지정하고 Wheel과 같은 폴더에 Robot.usda로 저장합니다. 다시 열어 두 참조가 모두 살아 있는지 확인합니다.

[바퀴 복구본](../../shared/assets/two_wheel/Wheel.usda) · [2륜 조립 완성본](../../shared/assets/two_wheel/Robot.usda)

**다음 날 연결** — 같은 반지름과 윤거를 유지하면서 바퀴 중심을 X = ±0.72 m로 복제하면 [Ch.1의 4륜 배치](../../../Ch.1/Robot.usda)가 됩니다. 지지점이 두 개에서 네 개로 늘면 정지 자세와 선회 시 횡방향 미끄러짐이 어떻게 달라질까요?
