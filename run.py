import json
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from google import genai

DATA_PATH = Path("data/2026/patents.json")
now_kst = datetime.now(timezone(timedelta(hours=9)))
today_str = now_kst.strftime("%Y-%m-%d")

sample_patents = [
    {
        "patent_id": "KR-2026-0001234",
        "company": "SK하이닉스",
        "title": "고대역폭 메모리 적층 구조 및 방열 개선",
        "abstract": "적층된 다이 사이의 열 저항을 낮추고 신호 전달 속도를 높이는 구조에 관한 발명이다.",
    }
]

client = genai.Client()


def pick_available_model() -> str:
    preferred = ["gemini-3.8-flash", "gemini-3.5-flash-lite", "gemini-2.5-flash-lite"]
    available_names = []
    for m in client.models.list():
        name = getattr(m, "name", "")
        short_name = name.replace("models/", "")
        if "gemini" in short_name and "embedding" not in short_name and "image" not in short_name and "audio" not in short_name:
            available_names.append(short_name)

    print("조회된 Gemini 모델 목록:", available_names[:10])
    for p in preferred:
        if p in available_names:
            return p
    if available_names:
        return available_names[0]
    raise RuntimeError("사용 가능한 Gemini 모델을 찾지 못했습니다.")


model_name = pick_available_model()
print("선택된 모델:", model_name)

existing_data = json.loads(DATA_PATH.read_text(encoding="utf-8")) if DATA_PATH.exists() else []
existing_ids = {item["patent_id"] for item in existing_data}

for patent in sample_patents:
    if patent["patent_id"] in existing_ids:
        continue
    res = client.models.generate_content(
        model=model_name,
        contents=f"다음 메모리 특허를 한국어로 3줄 요약해줘: {patent['title']} - {patent['abstract']}",
    )
    existing_data.append({
        "date": today_str,
        "patent_id": patent["patent_id"],
        "company": patent["company"],
        "title": patent["title"],
        "summary": (res.text or "").strip(),
    })
    time.sleep(3)

DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
DATA_PATH.write_text(json.dumps(existing_data, ensure_ascii=False, indent=2), encoding="utf-8")
print("완료! 저장 건수:", len(existing_data))
