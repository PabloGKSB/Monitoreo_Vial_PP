from datetime import datetime, timedelta, timezone

from fastapi.testclient import TestClient
import pytest

from src.shared_map import filter_features
from test_api import await_job
from test_central_api import central, upload  # noqa: F401  (fixture)

ROUTE = {"type": "Feature", "geometry": {"type": "LineString", "coordinates": [[-72.60, -38.70], [-72.50, -38.60]]},
         "properties": {"kind": "route"}}
REPORT = {"type": "Feature", "geometry": {"type": "Point", "coordinates": [-72.60, -38.70]},
          "properties": {"kind": "report", "event_type": "BACHE"}}
CANDIDATE = {"type": "Feature", "geometry": {"type": "Point", "coordinates": [-72.10, -38.10]},
             "properties": {"kind": "candidate", "event_type": "POSSIBLE_POTHOLE"}}
ALL = [ROUTE, REPORT, CANDIDATE]


def test_filter_by_kind_and_event_type_keeps_routes_out_of_event_filter():
    assert filter_features(ALL, kinds=["report", "candidate"]) == [REPORT, CANDIDATE]
    assert filter_features(ALL, event_types=["BACHE"]) == [ROUTE, REPORT]
    assert filter_features(ALL) == ALL


def test_bbox_keeps_points_inside_and_whole_routes_touching_it():
    near_end_of_route = (-72.55, -38.65, -72.45, -38.55)
    assert filter_features(ALL, bbox=near_end_of_route) == [ROUTE]
    around_candidate = (-72.2, -38.2, -72.0, -38.0)
    assert filter_features(ALL, bbox=around_candidate) == [CANDIDATE]
    assert filter_features(ALL, bbox=(0.0, 0.0, 1.0, 1.0)) == []


def test_map_endpoint_filters_by_date_kind_type_and_area(central):  # noqa: F811
    app, _, token, owner, _, _ = central
    with TestClient(app) as client:
        client.headers["Authorization"] = f"Bearer {token(owner)}"
        assert await_job(client, upload(client, token(owner)).json()["job_id"])["status"] == "COMPLETED"
        everything = client.get("/v1/map").json()
        kinds = {f["properties"]["kind"] for f in everything["features"]}
        assert {"route", "report"} <= kinds and everything["filters"]["bbox"] is None

        reports = client.get("/v1/map", params={"kind": "report"}).json()["features"]
        assert reports and {f["properties"]["kind"] for f in reports} == {"report"}
        other_type = client.get("/v1/map", params={"event_type": "CAMINO_MALO"}).json()["features"]
        assert {f["properties"]["kind"] for f in other_type} == {"route"}

        assert client.get("/v1/map", params={"bbox": "10,10,11,11"}).json()["features"] == []
        assert client.get("/v1/map", params={"bbox": "-72.7,-38.8,-72.5,-38.6"}).json()["features"]

        tomorrow = (datetime.now(timezone.utc) + timedelta(days=1)).isoformat()
        yesterday = (datetime.now(timezone.utc) - timedelta(days=1)).isoformat()
        assert client.get("/v1/map", params={"since": tomorrow}).json()["trips_in_page"] == 0
        assert client.get("/v1/map", params={"since": yesterday, "until": tomorrow}).json()["trips_in_page"] == 1
        assert client.get("/v1/map", params={"until": yesterday}).json()["trips_in_page"] == 0


@pytest.mark.parametrize("params", [
    {"bbox": "1,2,3"}, {"bbox": "a,b,c,d"}, {"bbox": "5,0,1,1"}, {"bbox": "0,0,200,1"}, {"bbox": "nan,0,1,1"},
    {"kind": "owner"}, {"since": "2026-11-14T00:00:00"},
    {"since": "2026-11-14T00:00:00Z", "until": "2026-11-13T00:00:00Z"},
])
def test_map_endpoint_rejects_invalid_filters(central, params):  # noqa: F811
    app, _, token, owner, _, _ = central
    with TestClient(app) as client:
        client.headers["Authorization"] = f"Bearer {token(owner)}"
        assert client.get("/v1/map", params=params).status_code == 422
