# Only English - DOCX Korean Remover & Merger

DOCX 파일에서 한국어(한글)를 자동으로 찾아 삭제하고, 여러 문서를 하나로 깔끔하게 합쳐주는 스마트한 데스크톱 도구입니다.

## 🚀 주요 기능

- **한국어 자동 제거**: `.docx` 파일 내의 모든 한글 캐릭터를 정교하게 탐지하여 삭제합니다.
- **문서 병합**: 여러 개의 파일을 한 번에 처리하고 하나의 결과물로 통합합니다.
- **네이티브 윈도우 앱**: 브라우저 없이 독립된 창에서 실행되는 전문적인 사용자 경험을 제공합니다.
- **파일 이름 자동 증가**: 저장 위치에 동일한 이름이 있으면 자동으로 `(1)`, `(2)`와 같이 숫자를 붙여 파일 덮어쓰기를 방지합니다.
- **스타일 유지**: 굵게, 기울임, 밑줄 등 기본적인 문서 서식을 최대한 유지하면서 작업합니다.
- **애플 스타일 UI**: 현대적이고 직관적인 드래그 앤 드롭 인터페이스를 갖추고 있습니다.

## 🛠 기술 스택

- **Backend**: Python, Flask
- **Frontend**: HTML5, CSS3, JavaScript (Vanilla JS)
- **Desktop Wrapper**: pywebview
- **Document Processing**: python-docx
- **Packaging**: PyInstaller

## 📂 설치 및 실행 방법

### 실행 파일 사용 (추천)
1. 본 저장소의 **[Releases]** 페이지에서 최신 버전의 `app.exe`를 다운로드합니다.
2. 파일을 실행하면 즉시 프로그램 창이 열립니다.

### 소스 코드로 실행
1. 저장소를 클론합니다:
   ```bash
   git clone https://github.com/username/03_ONLY_English.git
   ```
2. 필요 라이브러리를 설치합니다:
   ```bash
   pip install flask python-docx pywebview pillow
   ```
3. 프로그램을 실행합니다:
   ```bash
   python app.py
   ```

## 📝 사용 방법
1. 프로그램을 실행합니다.
2. 처리할 `.docx` 파일들을 드래그 앤 드롭으로 업로드 영역에 넣거나 클릭하여 선택합니다.
3. '문서 변환 및 합치기' 버튼을 클릭합니다.
4. 저장 창이 뜨면 결과물을 저장할 위치를 선택합니다.

## ⚖️ 라이선스
This work is licensed under a
[Creative Commons Attribution-ShareAlike 4.0 International License][cc-by-sa].

[![CC BY-SA 4.0][cc-by-sa-image]][cc-by-sa]

[cc-by-sa]: http://creativecommons.org/licenses/by-sa/4.0/
[cc-by-sa-image]: https://licensebuttons.net/l/by-sa/4.0/88x31.png
[cc-by-sa-shield]: https://img.shields.io/badge/License-CC%20BY--SA%204.0-lightgrey.svg

## 🖥️ 스크린샷
<img width="854" height="980" alt="image" src="https://github.com/user-attachments/assets/0e73d1e7-8fbd-408d-bd33-6136b1b176a8" />

