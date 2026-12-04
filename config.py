"""공용 설정 — 다른 파일은 langchain · langsmith 를 import 하기 **전에** 이 파일부터 import 한다.

  ★ 이유: LangSmith 는 환경 변수를 처음 읽을 때 기억해 둔다.
     여기서 프로젝트 이름을 정한 뒤에 라이브러리가 올라와야 trace 가 «recycle-bot-20241499» 로 간다.

  모델 · 전략은 전용 키 RECYCLE_* 로만 바꾼다 (.env 의 MODEL · EMBED_MODEL 은 읽지 않는다 — 수업 저장소에서 다른 주차 실습과 .env 를 같이 쓸 때 정한 규칙).
  RECYCLE_* 는 «실행 한 번 = 설정 하나» — 인덱스와 모델을 한 번만 읽어 계속 쓰기 때문에 실행 중에는 바뀌지 않는다.
"""

import os
import warnings
from pathlib import Path

from dotenv import load_dotenv

# langchain-community 0.4 는 import 할 때 «sunset(더 관리하지 않음)» 안내를 DeprecationWarning 으로 찍는다.
#   버전은 requirements.txt 로 고정돼 있어 이 봇의 동작과는 상관없다 → 터미널 · 캡처 맨 위 3줄만 가린다 (2026-12-04)
warnings.filterwarnings("ignore", message=r".*langchain-community.*sunset", category=DeprecationWarning)

load_dotenv()                                   # 저장소 맨 위의 .env (이 파일의 폴더부터 위로 올라가며 찾음)


def env(key: str, default: str) -> str:
    """환경 변수 — 없거나 **비어 있으면** 기본값.

    ★ .env.example 은 «키 이름만 · 값은 비움» 이다(14주차 안내 4절). 그것을 .env 로 복사하면 `RECYCLE_MODEL=` 같은 빈 줄이 생기고,
       load_dotenv 는 이를 빈 문자열로 넣는다 → os.getenv(key, 기본값) 은 "" 를 돌려줘 모델 이름이 빈칸이 된다. 그래서 빈 값도 «없음» 으로 본다.
    """
    value = os.getenv(key)
    return default if value is None or not value.strip() else value.strip()


# ★ LangSmith 프로젝트는 여기서 정한다 — .env 에 넣지 않아도 되고, .env 를 다른 실습과 같이 써도 trace 가 안 섞임
os.environ["LANGSMITH_PROJECT"] = env("RECYCLE_LANGSMITH_PROJECT", "recycle-bot-20241499")
# ★ 수업 7주차 실습의 .env 를 복사해 오면 LANGSMITH_AGENT_ID · _ENVIRONMENT(«에이전트 주소»)가 같이 들어 있다.
#    langsmith 0.16 은 프로젝트와 주소가 둘 다 있으면 EnvAddressError 로 trace 를 버린다 → 이 봇은 프로젝트만 쓴다 (2026-11-27 · 함정 29)
for _key in ("LANGSMITH_AGENT_ID", "LANGSMITH_AGENT_ENVIRONMENT"):
    os.environ.pop(_key, None)

HERE = Path(__file__).resolve().parent
DATA_DIR = HERE / "data"
INDEX_DIR = HERE / env("RECYCLE_INDEX", "index_recycle")   # 평가에서 비교용 인덱스로 바꿀 때만

# ★ 생성 모델 — 수업 기본 gemma3:4b 와 같은 인덱스 · 같은 30문항으로 비교해 채택 (2026-11-24 · eval_results/20261124-1535*~1538*)
#   gemma3:4b 15/30 · 자기모순 11  →  gemma4:e4b 29/30 · 자기모순 1 · 범위 밖 4/4 · 입력검증 2/2
MODEL = env("RECYCLE_MODEL", "gemma4:e4b")
EMBED_MODEL = env("RECYCLE_EMBED_MODEL", "hf.co/mykor/KURE-v1-gguf:Q8_0")

DOCS = [   # (파일, year, 출처에 쓸 짧은 이름)
    ("분리배출_가이드라인.pdf", 2018, "가이드라인"),
    ("분리배출_QA사례100_2026.pdf", 2026, "사례집"),
]
SHORT_NAME = {name: short for name, _, short in DOCS}

CHUNK_SIZE, CHUNK_OVERLAP = 400, 40
KO_SEPARATORS = ["\n\n", "\n", "다. ", ". ", " ", ""]
UNIT_MAX = 600          # 구조 단위(Q&A · FAQ · 품목)는 이 길이를 넘을 때만 재귀로 다시 자른다
MIN_BODY_CHARS = 30     # 가이드라인 **본문** 청크에만 적용 (품목사전은 평균 20자 — 걸면 대부분 사라진다)

TOP_K = 3               # 근거로 넘길 청크 수
FETCH_K = 10            # 재정렬 전에 넓게 가져올 후보 수
YEAR_RECENT = 2020      # 이 해 이후 문서를 «최신» 으로 본다
# ★ 아래 기본값은 evaluate.py 실측(2026-11-17)으로 채택한 값
#   YEAR_BONUS 0.09 = 0.5g (g = 0.180) — eval_results/20261117-153601-retrieval.md:
#     Top-3 23 → 23 (줄지 않음) · c1 ○ · 연도충돌 top-1 이 2026 2/4 → 4/4. 생성은 28/30 = 28/30 (…153652 ↔ …153846)
#   STRATEGY basic — multiquery 는 Top-3 20~21 로 오히려 낮고 5배 느림 (같은 파일)
#   PROMPT base — recent 는 27~28/30 + 자기모순 1 (…153750 · …153940)
YEAR_BONUS = float(env("RECYCLE_YEAR_BONUS", "0.09"))
STRATEGY = env("RECYCLE_STRATEGY", "basic")          # basic | multiquery
PROMPT_VARIANT = env("RECYCLE_PROMPT", "base")       # base | recent — E4 실험용 («더 최근 근거를 따른다» 한 줄)

TEMPERATURE, MAX_OUT, NUM_CTX = 0.1, 300, 4096
KEEP_ALIVE = 1800       # 초(30분) — Ollama 가 모델을 5분 만에 내리지 않게 (첫 답 20초 문제)
#                         ⚠️ 정수로 둘 것: OllamaEmbeddings 의 keep_alive 는 int 만 받는다 ("30m" 은 ValidationError)

# 생각(thinking) 모드 — qwen3.5 는 기본이 켜짐이라 답 앞에 긴 생각 글을 쓴다 → 기본은 끈다
#   off = think:false (생각 기능이 없는 gemma3:4b 도 받는다 — 2026-11-24 확인) · on = think:true · auto = 보내지 않음
REASONINGS = {"off": False, "on": True, "auto": None}
_reasoning = env("RECYCLE_REASONING", "off")
if _reasoning not in REASONINGS:
    raise SystemExit(f"RECYCLE_REASONING 은 {' | '.join(REASONINGS)} 중 하나여야 합니다 (지금: {_reasoning!r})")
REASONING = REASONINGS[_reasoning]

# ── 사진으로 묻기 — 사진은 «품목 이름 붙이기» 에만 쓰고, 답은 지금처럼 문서에서 (docs/photo-feature-plan.md) ──
# ★ 사진 모델 — 사진 20장 + 범위 밖 4장 실측으로 채택 (2026-11-24 · eval_results/20261124-161912-photo)
#   gemma4:e4b 한 모델은 이름을 뭉뚱그려(뽁뽁이 · 아이스팩 → «비닐봉투») 여러 시도에도 최고 8/20 →
#   qwen3.5:4b 가 문서 품목 목록에서 고르면 16/20. 둘 + KURE 를 함께 올려도 nvidia-smi 7.6 ~ 7.7GB (100% GPU)
#   한 모델로 돌리려면 RECYCLE_VISION_MODEL 을 RECYCLE_MODEL 과 같게
VISION_MODEL = env("RECYCLE_VISION_MODEL", "qwen3.5:4b")
PHOTO_SIDE = int(env("RECYCLE_PHOTO_SIDE", "768"))    # 긴 변을 이 픽셀까지 줄여 넣는다 (VRAM · 시간)
PHOTO_MAX_BYTES = 15 * 1024 * 1024                          # 슬랙에서 받을 사진 원본 상한
LABEL_MAX_OUT = 40                                          # 이름 붙이기는 짧게 — 토큰 상한
# 이름 붙이는 방식 — free: 모델이 이름을 지어냄 · pick: 문서의 품목 이름 목록(377개)에서 고름
#   qwen3.5:4b 에서 free 6/20 ↔ pick 16/20 (2026-11-24 · …160605 ↔ …160520) → pick
PHOTO_MODES = ("free", "pick")
PHOTO_MODE = env("RECYCLE_PHOTO_MODE", "pick")
if PHOTO_MODE not in PHOTO_MODES:
    raise SystemExit(f"RECYCLE_PHOTO_MODE 는 {' | '.join(PHOTO_MODES)} 중 하나여야 합니다 (지금: {PHOTO_MODE!r})")
# 사진 단계에서만 생각 모드를 따로 켤 수 있다 (답 단계는 REASONING 그대로) — 기본은 REASONING 과 같음
_photo_reasoning = env("RECYCLE_PHOTO_REASONING", _reasoning)
if _photo_reasoning not in REASONINGS:
    raise SystemExit(f"RECYCLE_PHOTO_REASONING 은 {' | '.join(REASONINGS)} 중 하나여야 합니다 (지금: {_photo_reasoning!r})")
PHOTO_REASONING = REASONINGS[_photo_reasoning]
PHOTO_THINK_OUT = 1024          # 생각 모드를 켜면 생각 글도 토큰 상한에 들어간다 — 넉넉히
# 검색어 — label: 붙인 이름만 · label+desc: pick 방식의 설명 줄도 함께 («투명한 비닐에 든 파란 젤 …»)
PHOTO_QUERIES = ("label", "label+desc")
PHOTO_QUERY = env("RECYCLE_PHOTO_QUERY", "label")
if PHOTO_QUERY not in PHOTO_QUERIES:
    raise SystemExit(f"RECYCLE_PHOTO_QUERY 는 {' | '.join(PHOTO_QUERIES)} 중 하나여야 합니다 (지금: {PHOTO_QUERY!r})")
UNKNOWN_LABEL = "모름"                                       # 비전 모델이 «물건이 아니다 · 모르겠다» 일 때
# 확신 기준 — 1위 거리가 PHOTO_MAX_DIST 보다 멀거나, 다른 품목 후보와의 거리 차가 PHOTO_MIN_GAP 보다 작으면 «되묻기».
#   0 = 쓰지 않음 (항상 답 + 다른 후보 표시). 값은 사진 실측으로 정한다 (evaluate.py photo 의 거리 표).
PHOTO_MAX_DIST = float(env("RECYCLE_PHOTO_MAX_DIST", "0"))
PHOTO_MIN_GAP = float(env("RECYCLE_PHOTO_MIN_GAP", "0"))
NOT_FOUND = "자료에서 찾지 못했습니다"
MAX_QUESTION = 300
TAG = "recycle-bot"

STRATEGIES = ("basic", "multiquery")
if STRATEGY not in STRATEGIES:
    raise SystemExit(f"RECYCLE_STRATEGY 는 {' | '.join(STRATEGIES)} 중 하나여야 합니다 (지금: {STRATEGY!r})")


def short_model(name: str = MODEL) -> str:
    """«hf.co/mykor/KURE-v1-gguf:Q8_0» → «KURE-v1» · «gemma4:e4b» → «gemma4:e4b» (슬랙 꼬리 줄 · 로그용).

    Ollama 공식 모델은 태그가 크기(4b · e4b)라 남기고, hf.co/… 는 태그가 양자화 방식이라 뗀다.
    """
    base = name.rsplit("/", 1)[-1]
    if name.startswith("hf.co/") or ":" not in base:
        return base.split(":", 1)[0].removesuffix("-gguf")
    return base
