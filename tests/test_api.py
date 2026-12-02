def test_health_returns_ok(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_ready_when_model_is_loaded(client):
    assert client.get("/ready").status_code == 200


def test_ready_fails_without_model(client_without_model):
    assert client_without_model.get("/ready").status_code == 503


def test_health_works_without_model(client_without_model):
    assert client_without_model.get("/health").status_code == 200


def test_predict_returns_probability(client, patient):
    response = client.post("/predict", json=patient)
    assert response.status_code == 200
    assert 0 <= response.json()["risk_probability"] <= 1


def test_high_risk_follows_threshold(client, patient):
    result = client.post("/predict", json=patient).json()
    assert result["high_risk"] == (result["risk_probability"] >= 0.5)


def test_predict_returns_model_version(client, patient):
    assert client.post("/predict", json=patient).json()["model_version"] == "test"


def test_predict_fails_without_model(client_without_model, patient):
    assert client_without_model.post("/predict", json=patient).status_code == 503


def test_missing_field_is_rejected(client, patient):
    del patient["age"]
    assert client.post("/predict", json=patient).status_code == 422


def test_age_out_of_range_is_rejected(client, patient):
    patient["age"] = 200
    assert client.post("/predict", json=patient).status_code == 422


def test_invalid_category_is_rejected(client, patient):
    patient["thalassemia"] = 5
    assert client.post("/predict", json=patient).status_code == 422


def test_model_info_shows_version_and_metrics(client):
    result = client.get("/model-info").json()
    assert result == {"version": "test", "metrics": {"roc_auc": 0.9}}
