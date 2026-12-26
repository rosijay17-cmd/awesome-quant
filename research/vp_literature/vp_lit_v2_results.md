# VP-LIT V2 results: timeframe grid (protocol 3786366b...6c17, commit 7920d31, registered before running)

21 variants, MES 500 RTH sessions 2024-12-11..2026-12-16, approximate profiles. Full table: vp_lit_v2_out.txt.
Check: the three V1 settings (S1 N=1, S2 N=1 B=30, S3 N=1 B=30) reproduce V1 exactly.
Bug fix (not a rule change): vp_common.profile could loop forever on composites with empty price gaps; V2 uses a copy that skips gaps. On all single sessions it gives identical levels (0 mismatches).

Result: 0 of 21 pass. 0 CANDIDATE, 0 LUCKY.
- S1 fade: lost in every window, both years (win rate 16-21%).
- S2 80% rule: no variant made money in both years; signs flip between years.
- S3 acceptance: best was N=5 B=15 (+$1,335, PF 1.22, 108 trades) but 2025 was -$61 at stress cost; it fails the both-years rule. Its neighbour N=5 B=30 lost -$856 in 2025.
Pattern: everything that made money did it in 2026 only (strong trend year). That is the market, not the profile.
Verdict: no volume-profile timeframe showed an edge on this data. Nothing goes to forward test. ORB C (+$2,688, PF 1.88, profitable both years) remains the reference.
