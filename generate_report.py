"""OrderLab 정적 보고서 생성 스크립트 (Level 5).

data/sample_orders.csv 의 매출을 계산해 site/index.html 을 만든다.
서버 런타임이 필요 없는 정적 파일이므로 GitHub Pages 로 그대로 배포할 수 있다.
"""

from pathlib import Path

from orderlab.csv_report import revenue_from_csv

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "data" / "sample_orders.csv"
SITE_DIR = BASE_DIR / "site"

HTML_TEMPLATE = """<!doctype html>
<html lang="ko">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>OrderLab 매출 보고서</title>
    <style>
      body {{
        font-family: system-ui, -apple-system, "Malgun Gothic", sans-serif;
        margin: 4rem auto;
        max-width: 40rem;
        padding: 0 1rem;
        color: #1f2328;
      }}
      h1 {{ font-size: 1.5rem; }}
      .value {{ font-size: 2.5rem; font-weight: 700; margin: 0.5rem 0; }}
      footer {{ margin-top: 3rem; color: #666; font-size: 0.875rem; }}
    </style>
  </head>
  <body>
    <h1>OrderLab 매출 보고서</h1>
    <p class="value">{revenue:,} KRW</p>
    <p>data/sample_orders.csv 의 단가 x 수량 합계입니다.</p>
    <footer>GitHub Actions 가 테스트를 통과한 main 브랜치에서 자동 생성했습니다.</footer>
  </body>
</html>
"""


def main() -> None:
    """매출을 계산해 정적 보고서를 만든다."""
    revenue = revenue_from_csv(DATA_FILE)
    SITE_DIR.mkdir(exist_ok=True)

    index = SITE_DIR / "index.html"
    index.write_text(HTML_TEMPLATE.format(revenue=revenue), encoding="utf-8")
    print(f"{index} 생성 완료 - 매출 {revenue:,} KRW")


if __name__ == "__main__":
    main()
