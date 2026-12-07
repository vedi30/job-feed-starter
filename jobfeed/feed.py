"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, re

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}


def load(path="data/jobs.json"):
    with open(path) as f:
        return json.load(f)


def _squash(text):
    """Trim and collapse inner whitespace."""
    return re.sub(r"\s+", " ", (text or "")).strip()


def normalize_city(city):
    c = _squash(city)
    # FIX 1: alias lookup was case-sensitive ("bangalore" matched, "Bangalore" did not)
    return CITY_ALIASES.get(c.lower(), c.title())


def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = (experience or "").lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    # FIX 2: was nums[-1] (the upper bound); the minimum is the first number
    return int(nums[0]) if nums else None


def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job.get("experience"))
    return y is not None and y <= 1


def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city)."""
    seen, out = set(), []
    for j in jobs:
        # FIX 3: key was case-sensitive and ignored city aliases. URL is not part of
        # the key, so tracking params like ?utm_source=... can't create fake duplicates.
        k = (
            _squash(j.get("company")).casefold(),
            _squash(j.get("title")).casefold(),
            normalize_city(j.get("city")).casefold(),
        )
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out


def fresher_feed(jobs):
    return [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs) if is_fresher(j)]


def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Filter jobs by city / title text / fresher flag. Newest first. Never mutates input."""
    cleaned = [dict(j, city=normalize_city(j.get("city"))) for j in dedupe(jobs)]
    if fresher_only:
        cleaned = [j for j in cleaned if is_fresher(j)]
    if city and _squash(city):
        want = normalize_city(city).casefold()
        cleaned = [j for j in cleaned if j["city"].casefold() == want]
    if role_contains and _squash(role_contains):
        needle = _squash(role_contains).casefold()
        cleaned = [j for j in cleaned if needle in _squash(j.get("title")).casefold()]
    # newest first; ISO dates sort as strings; missing dates go last
    return sorted(cleaned, key=lambda j: j.get("posted_on") or "", reverse=True)
