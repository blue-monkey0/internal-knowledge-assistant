from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_ingest_documents_returns_sample_documents() -> None:
    response = client.post("/ingest")

    assert response.status_code == 200

    body = response.json()

    assert body["status"] == "success"
    assert body["document_count"] == 3
    assert len(body["documents"]) == 3

    document_ids = {document["id"] for document in body["documents"]}

    assert "refund_policy" in document_ids
    assert "incident_response" in document_ids
    assert "product_faq" in document_ids
