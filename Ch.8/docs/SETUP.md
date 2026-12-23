# 실습 시작 준비

1. 저장소는 홈 폴더의 고정 위치에 둡니다: `~/NVIDIA-Omniverse-Books---Practice-Part/`.
   이 과정의 자료는 그 안의 `Ch.CBNU/`이며, 스크립트도 이 위치를 기준으로 파일을 찾습니다.
2. 강사가 제공한 Isaac Sim을 실행합니다.
3. File > Open에서 `Ch.CBNU/checkpoints/02_structured.usda`를 엽니다. Stage와 Property 창을 확인합니다.
4. 화면이 비어 보이면 `/World` 선택 후 F(Frame Selection)를 누릅니다.
5. Window > Script Editor에서 원하는 `scripts` 파일 전체를 바로 실행합니다. `00_start_here.py`는 선택적인 장면 확인용입니다.
6. 속성 변경 전 Timeline의 Stop을 누릅니다. 새 장면을 열기 전 `06_stop_tasks.py`로 교육용 비동기 작업을 중단합니다.
7. 원본 체크포인트는 덮어쓰지 않습니다. 결과는 `13_save_result.py`로 `Ch.CBNU/outputs`에 저장합니다.

## 다른 위치에 두었을 때

스크립트는 먼저 고정 위치를 확인하고, 없으면 열린 장면의 경로에서 `Ch.CBNU` 폴더를 찾습니다.
둘 다 실패하면 해당 스크립트의 `ROOT`를 자신의 `Ch.CBNU` 절대 경로로 바꿉니다.
`checkpoints`와 `shared`의 상대 위치는 바꾸지 않습니다.

## CAD 변환기와 Nucleus

- CAD 변환은 GUI(Convert Options) 또는 `scripts/14_cad_convert.py`로 진행합니다.
  변환기를 쓸 수 없으면 제공된 `shared/assets/cad/BX200L-C001.usd`를 사용합니다.
- Nucleus 서버는 강사가 현장에서 준비합니다. 접속 주소와 계정은 수업 중에 안내하며, 비밀번호는 저장소에 기록하지 않습니다.

설치나 확장 기능 문제는 강사에게 문의하세요.

## 기계공학 실습 파일

압축본을 사용하면 최상위 폴더 아래의 Ch.1, Ch.2, Ch.3, Ch.CBNU를 함께 둡니다. [진행표](../START_HERE.md)부터 시작하세요. 15·16번은 DropLab, 17번은 Fleet에서 실행합니다. 13번 Flatten 저장은 기존 단일 장비 실습 전용입니다.

Kit-CAE는 [준비 안내](../cae/README.md)를 따릅니다. 실습용 압축본에는 원본 Kit-CAE 샘플과 각 PC에서 생성하는 outputs가 포함되지 않습니다. 필요한 경우 폴더를 직접 생성한 후 기록지를 복사합니다.
