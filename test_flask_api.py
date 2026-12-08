from app import app


def assert_error(response, label):
    assert response.status_code == 400, (label, response.status_code)
    assert response.is_json and response.get_json().get("error"), label
    print(f"PASS {label}: {response.get_json()['error']}")


def main():
    client = app.test_client()
    health = client.get("/health")
    assert health.status_code == 200
    assert health.get_json() == {"status": "ok", "model_version": "v1"}
    print("PASS health:", health.get_json())

    valid = {
        "age_years": 4,
        "km_driven": 32000,
        "engine_cc": 150,
        "owner_count": 1,
        "brand_tier": 2,
    }
    response = client.post("/predict", json=valid)
    assert response.status_code == 200
    assert response.get_json()["model_version"] == "v1"
    assert isinstance(response.get_json()["predicted_price_inr"], int)
    print("PASS required single listing:", response.get_json())

    missing = valid.copy()
    del missing["engine_cc"]
    for label, listing in [
        ("missing field", missing),
        ("non-numeric value", {**valid, "engine_cc": "fast"}),
        ("age outside range", {**valid, "age_years": 31}),
        ("negative mileage", {**valid, "km_driven": -1}),
    ]:
        assert_error(client.post("/predict", json=listing), label)
    assert_error(client.post("/predict", data="plain text"), "non-JSON body")

    listings = [
        valid,
        {**valid, "age_years": 2, "km_driven": 12000, "engine_cc": 125},
        {**valid, "age_years": 10, "km_driven": 80000, "engine_cc": 350},
    ]
    prices = []
    for listing in listings:
        single = client.post("/predict", json=listing)
        assert single.status_code == 200
        prices.append(single.get_json()["predicted_price_inr"])

    batch = client.post("/predict_batch", json=listings)
    assert batch.status_code == 200
    assert batch.get_json()["predicted_prices_inr"] == prices
    print("PASS batch matches three single predictions:", prices)
    assert_error(client.post("/predict_batch", json=[]), "empty batch")
    assert_error(client.post("/predict_batch", json=[valid] * 101), "oversized batch")

    limit = client.post("/predict_batch", json=[valid] * 100)
    assert limit.status_code == 200
    assert limit.get_json()["predicted_prices_inr"] == [prices[0]] * 100
    print("PASS 100-listing batch")
    print("All Flask tests passed.")


if __name__ == "__main__":
    main()
