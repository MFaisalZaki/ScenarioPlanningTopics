#defined written/2.
#defined wroteNumeric/2.
#defined chainEdge/2.

#program base.

:- focal(V), not variable(V).

someFocal :- focal(_).

#program check(t).

focalWrite(TT) :- query(t), focal(V), written(V,TT),
                    not worldMoved(V,TT).
focalWrite(TT) :- query(t), focal(V), wroteNumeric(V,TT),
                    not worldMoved(V,TT).

focalMoved :- focalWrite(_).
:- query(t), someFocal, not focalMoved.

focalAncestor(TT)   :- focalWrite(TT).
focalAncestor(TT)   :- focalAncestor(T2), chainEdge(TT,T2), TT < T2.
focalAftermath(TT)  :- focalWrite(TT).
focalAftermath(TT)  :- focalAftermath(T2), chainEdge(T2,TT), T2 < TT.
relevant(TT) :- focalAncestor(TT).
relevant(TT) :- focalAftermath(TT).
:- relevance_strict = 1, query(t), someFocal, acted(TT), not relevant(TT).
