import csv, sys; sys.path.insert(0, '.')
from vp_common import *
sess = load(); fm = front_map(sess); tr = orb_c(sess, fm)
nt = {r['date']: float(r['gross']) for r in csv.DictReader(open('../orb_mes/orb_mes_nt8_C_trades_2yr.csv'))}
mine = {t['date']: t['gross'] for t in tr}
both = set(nt) & set(mine)
print('replica trades', len(tr), 'NT trades', len(nt), 'same dates', len(both),
      'only NT', len(set(nt) - set(mine)), 'only replica', len(set(mine) - set(nt)))
print('same-sign P&L on shared dates', sum((nt[d] > 0) == (mine[d] > 0) for d in both), '/', len(both))
print('gross replica', round(sum(mine.values())), 'NT', round(sum(nt.values())))
print('only NT', sorted(set(nt) - set(mine))[:15]); print('only replica', sorted(set(mine) - set(nt))[:15])
