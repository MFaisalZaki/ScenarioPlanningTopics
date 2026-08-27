#program base.

#show implausibility/4.

#program check(t).

#minimize { W*polish_sign@tier_polish,F,R,TT : implausibility(F,R,TT,W) }.

:- query(t), poolCap(P,B,t),
   #sum{ W,F,R,TT : implausibility(F,R,TT,W), inPool(F,P) } > (B*stress)/100.

unpooledFamily(F) :- query(t), implausibility(F,_,_,_), inPool(_,_),
                     not inPool(F,_).
#show unpooledFamily/1.
:- strict_pools = 1, unpooledFamily(_).
