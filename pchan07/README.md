# Cat Crosswalk (고양이 길 건너기 게임)

## 1. 프로젝트 개요
- Python `pygame` 라이브러리를 활용하여 제작한 2D 아케이드 미니게임입니다.
- 왼쪽 안전지대(START)에서 출발하여 왕복 7차선 도로를 달리는 다양한 속도와 크기의 차량을 피해 오른쪽 목표 지점(GOAL)까지 최단 시간 내에 도달하는 것이 목표입니다.
- 좌우 방향키(`←`, `→`)를 이용한 세밀한 이동 제어와 2프레임 걷기 애니메이션(발걸음 및 꼬리 흔들기)을 적용하여 조작감과 역동성을 높였습니다.

## 2. 데모 / 실행 예시
https://github.com/user-attachments/assets/5d812d35-6d09-4cb4-a66f-be85249248e8

## 3. 사용 패키지 및 버전
- `pygame==2.5.2`
- 설치 방법:
```bash
pip install -r requirements.txt
```

## 4. 실행 방법
```bash
python main.py
```
- **조작법:** 좌우 방향키(`←`, `→`) 이동 / 게임 종료 후 `R` 키를 눌러 재시작

## 5. 참고 자료 (References)
- Pygame 공식 문서: [https://www.pygame.org/docs/](https://www.pygame.org/docs/)
- 게임 아이디어 모티브 (고양이 길 건너기 쇼츠): [https://www.youtube.com/shorts/7aAJbtF1IqQ](https://www.youtube.com/shorts/7aAJbtF1IqQ)
