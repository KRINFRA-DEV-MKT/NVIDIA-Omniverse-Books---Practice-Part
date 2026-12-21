# 실습 자료 출처

기존 NVIDIA-Omniverse-CBNU-Workshop 자료(Ch.PSK)를 바탕으로 충북대학교 교육용 실습을 구성했습니다. CAD·도면은 기존 교재 Ch.3의 BX200L 자료, USD 합성 예제는 기존 Ch.2 LIVERPS 자료에서 가져왔습니다. 기존 자료의 권리 표기를 유지하며 새로운 라이선스를 부여하지 않습니다. 원본 에셋 기록은 [ASSET_MANIFEST.csv](ASSET_MANIFEST.csv)를 참고하세요.

온도·진동·다중 장비 CSV와 면별 온도 분포는 교육용 합성 데이터입니다. 실제 센서 측정 또는 CAE 해석 결과가 아닙니다.

`shared/assets/legacy_liverps/telemetryAttribute.py`는 기존 장면의 `/World/Equipment/Pump`를 전제로 한 참고 코드입니다. 이번 공통 장면의 상태 실습은 `scripts/05_replay_status.py`를 사용합니다.

## 기계공학 실습 추가 자료

- `shared/assets/two_wheel`과 `impact_lab`은 교육용으로 제작한 USD 형상입니다. 낙하 시험의 reference 폴더에는 Isaac Sim에서 기록한 예시가 있습니다. 실제 계측 데이터가 아닙니다.
- 10대 주행은 같은 저장소의 Ch.1 로봇을 재사용합니다. 노면 계수와 차체 COM은 비교 실험용 가정입니다.
- [Kit-CAE 예제](https://docs.omniverse.nvidia.com/guide-kit-cae/latest/v3/examples/index.html)의 01과 02는 별도 제공되는 샘플입니다. 충돌 데이터의 파일 헤더는 OpenRadioss이고 온도장은 CGNS 셀 데이터입니다. 기존 가상 CSV와 출처가 다릅니다. 로컬 생성본은 각 샘플의 이용 조건을 따릅니다.
