from unittest.mock import Mock, patch

import pytest
import requests

from agent.collectors.justjoin_it import JustJoinITCollector


def page(items, cursor=None):
    return Mock(**{"json.return_value": {"data": items, "meta": {"next": {"cursor": cursor}}}})


def test_default_categories_request_fifty_each():
    def fetch(url, *, params, headers, timeout):
        assert params["itemsCount"] == 50
        assert params["from"] == 0
        return page([{"slug": f"{params['categories']}-{i}"} for i in range(50)], 50)

    with patch("requests.get", side_effect=fetch) as get:
        results = JustJoinITCollector().collect()
    assert len(results) == 150
    assert [c.kwargs["params"]["categories"] for c in get.call_args_list] == [
        "data",
        "python",
        "devops",
    ]


def test_short_page_uses_cursor_and_caps_oversized_response():
    pages = [page([{"slug": "first"}], 10), page([{"slug": str(i)} for i in range(51)], 61)]
    with patch("requests.get", side_effect=pages) as get:
        results = JustJoinITCollector(["python"]).collect()
    assert get.call_args.kwargs["params"] == {"categories": "python", "from": 10, "itemsCount": 49}
    assert [r.id for r in results] == ["first", *map(str, range(49))]


@pytest.mark.parametrize(
    "failure",
    [
        requests.Timeout(),
        Mock(**{"json.return_value": {}}),
        Mock(**{"raise_for_status.side_effect": requests.HTTPError()}),
    ],
)
def test_failure_keeps_partial_results_and_continues(failure, caplog):
    pages = [
        page([{"slug": "a"}, {"slug": "bad", "title": None}, {}, {"slug": "b"}], 4),
        failure,
        Mock(**{"json.return_value": [{"slug": "a"}, {"slug": "c"}]}),
    ]
    with patch("requests.get", side_effect=pages):
        results = JustJoinITCollector(["data", "python"]).collect()
    assert [r.id for r in results] == ["a", "b", "c"]
    assert "malformed" in caplog.text
    assert "offset 4 failed" in caplog.text


@pytest.mark.parametrize("last", [page([], 20), page([{"slug": "a"}], 10), page([{"slug": "a"}])])
def test_stops_on_empty_page_or_repeated_or_missing_cursor(last):
    with patch("requests.get", side_effect=[page([{"slug": "a"}], 10), last]):
        assert [r.id for r in JustJoinITCollector(["data"]).collect()] == ["a"]
