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
existing_data = json.loads(DATA_PATH.read_text(encoding="utf-8")) if DATA_PATH.exists() else []
existing_ids = {item["patent_id"] for item in existing_data}


def summarize_with_retry(prompt: str) -> str:
    models = ["gemini-2.5-flash", "gemini-2.5-flash-lite"]
    last_error = None
    for model_name in models:
        for attempt in range(3):
            try:
                res = client.models.generate_content(model=model_name, contents=prompt)
                return (res.text or "").strip()
            except Exception as e:
                last_error = e
                print(f"[{model_name}] 시도 {attempt + 1} 실패: {e}")
                time.sleep(10)
    raise RuntimeError(f"모든 모델 재시도 실패: {last_error}")


for patent in sample_patents:
    if patent["patent_id"] in existing_ids:
        continue
    summary_text = summarize_with_retry(
        f"다음 메모리 특허를 한국어로 3줄 요약해줘: {patent['title']} - {patent['abstract']}"
    )
    existing_data.append({
        "date": today_str,
        "patent_id": patent["patent_id"],
        "company": patent["company"],
        "title": patent["title"],
        "summary": summary_text,
    })
    time.sleep(5)

DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
DATA_PATH.write_text(json.dumps(existing_data, ensure_ascii=False, indent=2), encoding="utf-8")
print("완료! 저장 건수:", len(existing_data))
