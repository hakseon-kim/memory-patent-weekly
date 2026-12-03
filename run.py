import json
import time
from datetime import datetime, timezone, timedelta
from pathlib import Path
from google import genai

# 1. 저장할 파일 위치
DATA_PATH = Path("data/2026/patents.json")

# 2. 오늘 날짜 (한국 시간 KST)
now_kst = datetime.now(timezone(timedelta(hours=9)))
today_str = now_kst.strftime("%Y-%m-%d")

# 3. 예시 특허 데이터 (나중에 실제 특허 API 연결 자리)
sample_patents = [
    {
        "patent_id": "KR-2026-0001234",
        "company": "SK하이닉스",
        "title": "고대역폭 메모리 적층 구조 및 방열 개선",
        "abstract": "적층된 다이 사이의 열 저항을 낮추고 신호 전달 속도를 높이는 구조에 관한 발명이다."
    }
]

# GEMINI_API_KEY 환경변수를 자동으로 읽어옵니다.
client = genai.Client()

# 기존 저장된 데이터 불러오기
if DATA_PATH.exists():
    existing_data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
else:
    existing_data = []

existing_ids = {item["patent_id"] for item in existing_data}
added_count = 0

for patent in sample_patents:
    if patent["patent_id"] in existing_ids:
        continue

    prompt = f"""
다음 메모리 반도체 특허를 초보자도 이해하기 쉽게 한국어로 요약해줘.
- 회사: {patent['company']}
- 제목: {patent['title']}
- 내용: {patent['abstract']}

형식:
1) 메모리 종류(HBM / DRAM / NAND / 기타)
2) 한 줄 요약
3) 핵심 포인트 2줄
"""

    res = client.models.generate_content(
        model="gemini-3.8-flash",
        contents=prompt,
    )

    existing_data.append({
        "date": today_str,
        "patent_id": patent["patent_id"],
        "company": patent["company"],
        "title": patent["title"],
        "summary": res.text.strip(),
    })
    added_count += 1

    # 무료 API 분당 호출 제한(RPM)을 피하기 위해 5초 대기
    time.sleep(5)

DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
DATA_PATH.write_text(
    json.dumps(existing_data, ensure_ascii=False, indent=2),
    encoding="utf-8",
)
print(f"완료! 신규 {added_count}건 추가, 총 {len(existing_data)}건 저장됨.")
