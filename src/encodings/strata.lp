%% Severity strata — ASP port of pick_strata's absolute scheme and the SMT
%% __encode_delta__ dimension. The active stratum arrives as a constant
%% (`-c stratum=war` etc.; the driver always passes one, `none` disables);
%% the term-equality guard prunes inactive rules at grounding.
%%
%% Absolute (all-neutral start): war = some dyad in conflict at the end;
%% crisis = some dyad hostile, none in conflict; calm = nothing above tense.
%%
%% Delta (grounded start): lvl0(A,B,L) — the dyad's initial ladder level,
%% first-true in severity order, default neutral=0 — is derived below from
%% the initialState facts (ladder/2 and dyad/2 come from signature.lp).
%% new_war = some dyad newly in conflict; escalation = some dyad above its
%% initial level, no new war; resolution = nothing escalated, some standing
%% war ended; frozen = nothing escalated, standing wars endure. The four
%% partition the final-state space, so the union of per-stratum runs stays
%% behaviour-diverse.

lvl0raw(A, B, M) :- dyad(A, B),
                    M = #min { L : ladder(N, L),
                               initialState(variable((N, A, B)), value(variable((N, A, B)), true)) ; 4 }.
lvl0(A, B, M) :- lvl0raw(A, B, M), M < 4.
lvl0(A, B, 0) :- lvl0raw(A, B, 4).

conflictDyadF(A, B) :- holds(variable(("in_conflict", A, B)), value(variable(("in_conflict", A, B)), true), horizon), dyad(A, B).
hostileDyadF(A, B)  :- holds(variable(("hostile", A, B)), value(variable(("hostile", A, B)), true), horizon), dyad(A, B).

conflictF :- conflictDyadF(A, B).
hostileF  :- hostileDyadF(A, B).

% ---- absolute strata ----
:- stratum = war,    not conflictF.
:- stratum = crisis, conflictF.
:- stratum = crisis, not hostileF.
:- stratum = calm,   conflictF.
:- stratum = calm,   hostileF.

% ---- delta strata ----
roseSome :- lvl0(A, B, M0), ladder(N, L), L > M0,
            holds(variable((N, A, B)), value(variable((N, A, B)), true), horizon), dyad(A, B).
newWarSome   :- lvl0(A, B, M0), M0 < 3, conflictDyadF(A, B).
resolvedSome :- lvl0(A, B, 3), not conflictDyadF(A, B), dyad(A, B).

:- stratum = new_war,    not newWarSome.
:- stratum = escalation, newWarSome.
:- stratum = escalation, not roseSome.
:- stratum = resolution, roseSome.
:- stratum = resolution, not resolvedSome.
:- stratum = frozen,     roseSome.
:- stratum = frozen,     resolvedSome.

#defined ladder/2.
#defined dyad/2.
#defined initialState/2.
