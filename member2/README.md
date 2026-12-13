# NoteScan — 공부·독서 노트 스캔 및 도형·레이아웃 자동 정리 도구

노트·책 페이지·도형 사진의 기울기·조명을 보정하고, 사각형·원·다각형 등 도형 및 레이아웃 영역을 검출해 읽기 순서로 정렬된 이미지와 JSON 데이터를 생성하는 Python 오픈소스 프로젝트입니다.

## 개발자
- 202634741 박승우

## 실행 화면

### 초기 화면
![초기 화면](assets/screen_init.png)

### 스캔 보정 및 레이아웃 정리 결과
![정리 결과](assets/screen_result.png)

## 주요 기능
- JPG, PNG, WEBP 이미지 업로드
- 자동 원근 보정 및 명암 균일화(`clean`) / 흑백 스캔(`scan`) / 원본 유지(`none`) 모드 지원
- 윤곽선·다각형 근사·원형도 기반 도형 및 레이아웃 영역 검출
- 좌표 `(y, x)` 기준 읽기 순서 번호 부여 및 결과 PNG·JSON 다운로드

## 설치 및 실행 (Python 3.10~3.12 권장)
```bash
python -m venv .venv
# Windows (PowerShell)
.\.venv\Scripts\Activate.ps1
# macOS / Linux
source .venv/bin/activate
```
## 알고리즘
입력 이미지를 최대 변 길이 기준으로 리사이즈한 뒤, 외곽 사각형 후보를 찾아 원근 변환을 수행합니다. 이후 양방향 필터와 CLAHE 또는 적응형 이진화로 조명을 보정한 다음, Canny 엣지와 윤곽선 검출을 통해 일정 면적(`min_area`) 이상의 도형·영역을 추출하고 행/열 순서로 정렬합니다.

## 구성
- `app.py` : Streamlit 웹 UI
- `notescan/preprocess.py` : 리사이즈, 원근 보정, 명암·스캔 전처리
- `notescan/layout.py` : 도형·영역 검출, 읽기 순서 정렬, 결과 이미지 및 JSON 생성
- `tests/test_layout.py` : 단위 테스트
- `requirements.txt` : 설치 패키지와 버전

## 패키지
- Streamlit 1.41.1
- opencv-python-headless 4.10.0.84
- NumPy 1.26.4
- Pillow 11.1.0

## 참고 자료
- OpenCV 공식 문서 (Geometric Transformations, Structural Analysis and Shape Descriptors, Canny Edge Detection)
- Streamlit 공식 문서
pip install -r requirements.txt
streamlit run app.py
