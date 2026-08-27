%% strategy.lp -- the strategy under test: wind-tunnelling, from
%% scripted moves to standing policies (v4, NEW).
%%
%% The scenario literature wind-tunnels a strategy by exploring it
%% "within a fictional scenario game" (CSF): pin what the strategy
%% commits to, bar what it forswears, then generate -- the futures
%% that come back are the tunnel. v3 had the SCRIPTED half; this
%% module restores it under plain names and adds the half war-gaming
%% actually needs: a strategy is not a fixed move list but a STANDING
%% POLICY -- a conditional commitment ("if X mobilizes, sanction
%% within two beats"). Deterrence doctrine gives the vocabulary: a
%% RED LINE, and the RESPONSE its crossing demands.
%%
%% All instruments are per-run analyst facts, inert when absent, and
%% CONSTRAINTS: a strategy the world cannot execute is UNSAT -- the
%% strategy does not survive contact, which is what the tunnel is
%% for. Two policy halves that do not name each other are a loud
%% authoring error.
%%
%% The scripted moves:
%%
%%   commit(A, TT)         the exact compiled action A is the beat at
%%                         TT -- A in occurs/2 spelling,
%%                         action((@q("class"), args...)).
%%   commitOn(C, S, T, TT) the class-level form: some C-class beat by
%%                         S on T at beat TT (told/4, the principals'
%%                         normal form).
%%   refrain(C)            the forsworn move: no C-class beat is told.
%%   refrainOn(C, S, T)    ...none by S on T.
%%   sitsOut(A)            the benched actor: A initiates no beat
%%                         (the withdrawal probe).
%%
%% The standing policy (NEW):
%%
%%   redLine(P, C, S, T)     policy P's trigger: a C-class beat by S
%%                           on T crosses the line.
%%   response(P, C, X, Y, K) crossing P demands a C-class beat by X
%%                           on Y within K beats of the crossing.
%%
%% Every telling in which the line is crossed must contain the
%% response inside the window -- HARD: a telling where the strategy
%% does not respond is not testing that strategy. A crossing so late
%% that its window runs past the horizon is unjudgeable and waived
%% (the same mercy the dangling charge shows the last beats). Each
%% crossing opens its own window; one response beat inside two
%% overlapping windows serves both. A policy conflicting with a
%% refrain -- or with the world -- is UNSAT: the strategy is
%% incoherent, and that verdict is the finding.
%%
%% Read-back: crossed(P, TT) -- which red lines this telling crossed,
%% and when. Shown, so the tunnel's report carries the triggers.
%%
%% Reads reification (told/4, eventName, actor) and the planner's
%% occurs/2. Needs no consts; windows arrive in the data.

%% ========================================================================
#program base.

% a policy must have both halves -- loud, not inert
:- redLine(P,_,_,_),    not policyResponds(P).
:- response(P,_,_,_,_), not policyTriggers(P).
policyResponds(P) :- response(P,_,_,_,_).
policyTriggers(P) :- redLine(P,_,_,_).

%% ========================================================================
#program check(t).

%% ---- the scripted moves -------------------------------------------------
:- query(t), commit(A,TT),        not occurs(A,TT).
:- query(t), commitOn(C,S,T,TT),  not told(C,S,T,TT).
:- query(t), refrain(C),          eventName(C,_).
:- query(t), refrainOn(C,S,T),    told(C,S,T,_).
:- query(t), sitsOut(A),          actor(A,_).

%% ---- the standing policy ------------------------------------------------
% the crossing: a red-line beat was told
crossed(P,TT) :- query(t), redLine(P,C,S,T), told(C,S,T,TT).

% the response arrived inside the crossing's window
respondedTo(P,TT) :- crossed(P,TT), response(P,C,X,Y,K),
                     told(C,X,Y,TR), TT < TR, TR <= TT+K.

% a judgeable crossing (window inside the horizon) must be answered
:- query(t), crossed(P,TT), response(P,_,_,_,K), TT + K <= t,
   not respondedTo(P,TT).

#show crossed/2.
