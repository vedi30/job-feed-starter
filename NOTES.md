# NOTES
**What broke (3 bugs in jobfeed/feed.py):**
1. `min_years` used the LAST number, so "0-2 yrs" -> 2 and "1-3 years" -> 3; freshers were dropped. Now uses the first number.
2. `normalize_city` alias lookup was case-sensitive ("Bangalore" missed, only "bangalore" hit). Now lowercases before lookup.
3. `dedupe` key was case-sensitive and ignored city aliases ("Pune" vs "pune"). Now casefolds company/title and uses the normalized city. URL is not in the key, so `?utm_` params don't matter.
**What I added:** `search(jobs, city, role_contains, fresher_only=True)` (alias-aware, case-insensitive, newest first, doesn't mutate input) + Flask `GET /jobs?city=&q=&fresher_only=`. Extra tests in tests/test_search.py.
**Threw away / not done:** no frontend track; no auth/pagination. Not deployed from my side unless a live URL is in the form. "Senior ..." titles tagged Fresher are kept (data says Fresher, I did not judge titles).
