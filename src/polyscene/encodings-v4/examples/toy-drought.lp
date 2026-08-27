#program step(t).

driver(S,T,drought_truce,none,t) :- warmBeat(S,T,t), happened(dry_spell,TT), TT <= t.
