from uuid import uuid4

from playwright.sync_api import Page, expect


BASE_URL = "http://127.0.0.1:8001"

# 대시보드 정상 접근 및 화면 검증
def test_dashboard_smoke(page: Page):

    response = page.goto(f"{BASE_URL}/dashboard/")

    assert response is not None
    assert response.status == 200

    expect(page.locator(".identity")).to_contain_text(
        "AI 의사결정 모니터"
    )

# API 평가 결과와 대시보드 간 데이터 일관성 검증
def test_alert_flow(page: Page):

    event_id = f"playwright-{uuid4().hex}"

    # 1. 테스트 이벤트 생성
    response = page.request.post(
        f"{BASE_URL}/evaluate",
        data={
            "event_id": event_id,
            "decision_type": "approve",
            "confidence": 0.3,
            "latency_ms": 2800,
            "model_version": None,
            "error_code": None,
            "metadata": {}
        }
    )

    # 2. API 평가 결과 검증
    assert response.status == 201

    alert = response.json()

    assert alert["level"] == "WARN"
    assert alert["risk_score"] == 5
    assert alert["uncertainty_score"] == 1
    assert alert["human_required"] is True

    alert_id = alert["alert_id"]

    # 3. 대시보드 접속
    page.goto(f"{BASE_URL}/dashboard/")

    # 4. Alert 목록 검증
    row = page.locator(f"#row-{alert_id}")

    expect(row).to_be_visible()
    expect(row).to_contain_text(event_id)
    expect(row.locator(".sev")).to_have_text("WARN")
    expect(row.locator(".review-status")).to_have_text("검토 필요")

    # 5. 상세 보기 버튼 클릭
    row.locator("[data-select]").click()

    # 6. 상세 화면 데이터 검증
    detail = page.locator("#detail-content")

    expect(detail).to_contain_text(event_id)
    expect(detail).to_contain_text(alert["trace_id"])
