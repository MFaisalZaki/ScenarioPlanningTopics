%% relevance.lp -- relevance to the focal question (v4, NEW).
%%
%% The scenario literature's third quality requirement. Scenario work
%% STARTS with a focal issue or decision (Schwartz's step one; CSF's
%% focal question), and a scenario is valid only if it speaks to it
%% (Wilson's relevance criterion). Nothing in the kernel represents
%% the focal question, so a telling about entirely peripheral matters
%% satisfies every other constraint. This layer models the question
%% as DATA:
%%
%%   concern(V)   a compiled variable the focal question is about --
%%                boolean or numeric, in the compiled spelling. Their
%%                natural channel is the facts side of a run
%%                (Topic.facts(), task.extra_facts); a topic may ship
%%                standing ones. Inert when absent; a concern naming
%%                no compiled variable is UNSAT, the loud failure.
%%
%% Two grades of requirement:
%%
%%   THE FLOOR (always on when any concern is declared): the story
%%   bears on the question -- at least one beat writes some concern
%%   variable. Deliberately weaker than "the closing state differs":
%%   a story where the feared thing rises and then subsides is highly
%%   relevant despite closing where it opened.
%%
%%   THE STRICT FORM (-c relevance_strict=1): every beat earns its
%%   telling -- every told beat lies in the backward closure over
%%   chainEdge from the concern-writing beats. No irrelevant
%%   subplots: the whole story is causally rooted in the focal
%%   question. This is the signpost computation of v3's foresight
%%   with the roles reversed -- there the closure was a read-out
%%   ("watch these beats"), here membership is mandatory. Off by
%%   default because it inherits the chain's known blind spots (see
%%   chain.lp's numeric-sum seam): a genuinely relevant beat the
%%   chain cannot see would be over-rejected.
%%
%% What this layer deliberately does NOT do: model relevance through
%% objectives. An optimizer preference can make tellings MORE relevant
%% but cannot guarantee anything -- with no admissible relevant story
%% it happily returns an irrelevant one. The requirement is a
%% constraint; the "prefer the most relevant" layers (stakes, depth)
%% return later, above it.
%%
%% Reads planner facts (variable/1), chain.lp (written, wroteNumeric,
%% chainEdge -- all #defined, so a subset load without chain.lp
%% leaves only the floor's boolean half... see below) and core
%% (acted). Depends on tuning.lp (relevance_strict).

#defined written/2.       % chain.lp
#defined wroteNumeric/2.  % chain.lp
#defined chainEdge/2.     % chain.lp + the topic's narrative edges

%% ========================================================================
#program base.

% well-formedness: a concern must name a compiled variable
:- concern(V), not variable(V).

someConcern :- concern(_).

%% ========================================================================
#program check(t).

% the beats that write what the question is about
concernWrite(TT) :- query(t), concern(V), written(V,TT).
concernWrite(TT) :- query(t), concern(V), wroteNumeric(V,TT).

% --- the floor: the story bears on the question --------------------------
concernMoved :- concernWrite(_).
:- query(t), someConcern, not concernMoved.

% --- the strict form: every beat earns its telling -----------------------
% the closure, backwards over the chain's open edge bus: a beat is
% relevant when it writes a concern or when a relevant beat leans on
% it, however indirectly
relevant(TT) :- concernWrite(TT).
relevant(TT) :- relevant(T2), chainEdge(TT,T2), TT < T2.
:- relevance_strict = 1, query(t), someConcern, acted(TT), not relevant(TT).
