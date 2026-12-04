# 최종 보고서 만들기 스크립트 (백업 브랜치 `report-build` 전용)

`report/` 의 최종 보고서(Word · PDF)를 만드는 스크립트입니다. 제출본 `main` 에는 넣지 않고, PC 가 초기화돼도 다시 만들 수 있게 이 브랜치에만 둡니다.

| 파일 | 하는 일 |
|---|---|
| `build_report.js` | 보고서 본문 전체 → `.docx` (docx npm) — 글 · 표 · 그림 · 쪽 배치 규칙이 모두 여기 |
| `make.ps1` | `build_report.js` → Word(COM)로 PDF → `pages\pNN.png` 쪽 그림(검토용) |
| `render.py` · `sheet.py` | PDF → 쪽 그림 (PyMuPDF) · 쪽 그림 → 한 장 모아 보기 (Pillow) |
| `캡처/shot_wt.ps1` · `inner_wt.ps1` | 제출 캡처 ① — Windows Terminal 새 창에서 `build_index.py --show` 를 실행해 그 창만 찍기 |

## 복원 → 만들기 (Git Bash · 저장소 맨 위에서)

```bash
git fetch origin report-build
D="/c/Users/USER/Documents/미니프로젝트_최종보고서/만들기"; mkdir -p "$D"
git archive --format=tar origin/report-build:report/build | tar -x -C "$D"
cd "$D" && npm install docx && ../../GitHub/recycle-rag-slack-bot/venv/Scripts/python.exe -m pip install --target pylib pymupdf
```

```powershell
# PowerShell — 항상 -ShowImg (부록 A 의 ① 캡처 그림). -Commit = 보고서가 설명하는 코드의 커밋
powershell -ExecutionPolicy Bypass -File "C:\Users\USER\Documents\미니프로젝트_최종보고서\만들기\make.ps1" -Commit <해시> -ShowImg
```

나온 `..\20241499_장진석_최종보고서.pdf` · `.docx` 를 저장소 `report/` 로 복사해 커밋합니다. 저장소가 다른 곳이면 `-Repo <저장소 폴더>`.
`build_report.js` 를 고쳤으면 이 브랜치에도 다시 커밋해 둡니다.
