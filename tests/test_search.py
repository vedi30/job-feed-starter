from jobfeed.feed import load, search

JOBS = load("data/jobs.json")

def test_default_is_fresher_only_newest_first():
    r = search(JOBS)
    assert r and all(j["experience"] for j in r)
    dates = [j["posted_on"] for j in r]
    assert dates == sorted(dates, reverse=True)

def test_city_filter_uses_aliases_and_case():
    for q in ("bangalore", "BENGALURU", " Bangalore "):
        r = search(JOBS, city=q)
        assert r and all(j["city"] == "Bengaluru" for j in r)

def test_role_filter_case_insensitive():
    r = search(JOBS, role_contains="ANALYST")
    assert r and all("analyst" in j["title"].lower() for j in r)

def test_fresher_only_false_returns_more():
    assert len(search(JOBS, fresher_only=False)) > len(search(JOBS))

def test_does_not_mutate_input():
    before = [dict(j) for j in JOBS]
    search(JOBS, city="Pune")
    assert JOBS == before

def test_no_duplicates_in_results():
    r = search(JOBS, fresher_only=False)
    keys = [(j["company"].lower(), j["title"].lower(), j["city"].lower()) for j in r]
    assert len(keys) == len(set(keys))
