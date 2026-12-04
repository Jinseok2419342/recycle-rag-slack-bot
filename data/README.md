# data/ — RAG 자료 (원본 PDF 는 저장소에 없음)

이 봇이 검색하는 문서 2건입니다. **원본 PDF 는 GitHub 에 올리지 않습니다**(14주차 최종 제출 안내 4절 — «내 RAG 자료 원본은 올리지 않고 출처만 적는다»).
아래 주소에서 받아 **이 폴더에 이 이름 그대로** 두면 `build_index.py` 가 읽습니다(`.gitignore` 의 `/data/*.pdf` 라 커밋되지 않음).

| 파일 이름 (이대로 저장) | 문서 | 발행 | 분량 | 받는 곳 |
|---|---|---|---|---|
| `분리배출_가이드라인.pdf` | 환경부 «재활용품 분리배출 가이드라인» | 2018 | 36쪽 · 4,802,345바이트 | 원 출처: 환경부 사전정보공표 → [분리의 정석](https://분리배출.kr) 연결 자료 · 받는 주소: [sustainability.korea.ac.kr 게시본](https://sustainability.korea.ac.kr/files/Separation%20and%20discharge%20guide%20for%20recycling%20items%20(Ministry%20of%20Environment).pdf) |
| `분리배출_QA사례100_2026.pdf` | 한국폐기물협회 «2026년도 내 손안의 분리배출 앱 Q&A 사례 100» | 2026.03 | 52쪽 · 68,862,868바이트 (+32 — 아래) | [한국폐기물협회 공지](https://www.kwaste.or.kr/community/01.php?admin_mode=read&no=6128) 의 첨부 |

PowerShell 로 받기 (저장소 맨 위에서):

```powershell
Invoke-WebRequest "https://sustainability.korea.ac.kr/files/Separation%20and%20discharge%20guide%20for%20recycling%20items%20(Ministry%20of%20Environment).pdf" -OutFile "data\분리배출_가이드라인.pdf"
Invoke-WebRequest "https://www.kwaste.or.kr/lib/fileDownload.php?save_file=attachment_202605081124500.29008db5d7c61e61718f7a154de14539.pdf&file_name=QA100.pdf" -OutFile "data\분리배출_QA사례100_2026.pdf"
Get-ChildItem data\*.pdf | Select-Object Name, Length     # 4802345 · 68862868 또는 68862900 이면 OK
```

- **받은 파일이 맞는지는 `python build_index.py --check` 가 가립니다** — 15항목이 모두 ✅ 이고 456청크면 이 저장소의 기록과 같은 인덱스가 만들어집니다.
- 가이드라인 sha256 `CDCA157A0A9C029E0EE4307416EB270E91326CD98B4B921980B58387E9B3D6D7` (2026-12-04 위 주소에서 받은 파일 = 11-13 부터 쓰던 파일).
- 사례집은 2026-12-04 부터 협회 서버가 PDF 끝(`%%EOF` 뒤)에 `<script>window.close();</script>` **32바이트**를 덧붙여 보냅니다(68,862,900바이트).
  PDF 본문은 그 앞에서 끝나 그대로 써도 `--check` 15항목이 통과합니다. 앞 68,862,868바이트의 sha256 은 `E4A1E56A67A0E79F120E037C9C563E33EEB0D30EB4B322C1C4C754F8615D84F7`.
- 받는 주소가 막히면 위 «원 출처» · 협회 공지 글의 첨부파일을 브라우저로 받아 같은 이름으로 저장한 뒤 `--check` 로 확인합니다.
