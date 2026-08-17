%% reification.lp -- pure vocabulary: occurs/2 and holds/3 unpacked (v2).
%%
%% Derives no charge and no objective. It turns the planner's occurs/2
%% into name+arguments (event1..event4, eventName, involved, actor) and
%% the planner's holds/3 into boolean fluents by name (holds1/holds2).
%% Its one constraint is the arity canary at the bottom: a beat this
%% schema cannot unpack must fail loudly, not escape judgment. This is
%% what a topic file depends on most heavily, so it is a base module
%% every subset keeps.
%%
%% NEW in v2: told/4, the principals' normal form -- any beat of two or
%% more arguments keyed on its first two. The repetition family's
%% retold rules collapse onto it (v1 spelled them per arity), and a
%% topic can key its own dramaturgy on one predicate instead of three.
%%
%% Reads planner predicates (occurs/2, holds/3) only. @base/1 (from
%% runtime.lp) is called here, so runtime.lp is required whenever this
%% module is loaded.

%% ========================================================================
#program base.

holds1(N,A,0)   :- holds(variable((N,A)),   value(variable((N,A)),true),   0).
holds2(N,A,B,0) :- holds(variable((N,A,B)), value(variable((N,A,B)),true), 0).

%% ========================================================================
#program step(t).

% occurs/2 unpacked by arity into name + args (@base strips the
% compiled _N variant suffixes)
event1(@base(N),A,t)       :- occurs(action((N,A)), t).
event2(@base(N),A,B,t)     :- occurs(action((N,A,B)), t).
event3(@base(N),A,B,C,t)   :- occurs(action((N,A,B,C)), t).
event4(@base(N),A,B,C,D,t) :- occurs(action((N,A,B,C,D)), t).

eventName(N,t) :- event1(N,_,t).
eventName(N,t) :- event2(N,_,_,t).
eventName(N,t) :- event3(N,_,_,_,t).
eventName(N,t) :- event4(N,_,_,_,_,t).

% the principals' normal form: any beat of 2+ arguments, keyed on its
% first two (the (actor, counterpart) convention). told/4 deliberately
% forgets the arity: PDDL action names are unique per domain, so two
% told atoms with the same name always came from the same schema and
% no cross-arity join can arise
told(N,A,B,t) :- event2(N,A,B,t).
told(N,A,B,t) :- event3(N,A,B,_,t).
told(N,A,B,t) :- event4(N,A,B,_,_,t).

involved(A,t) :- event1(_,A,t).
involved(A,t) :- event2(_,A,_,t).     involved(B,t) :- event2(_,_,B,t).
involved(A,t) :- event3(_,A,_,_,t).   involved(B,t) :- event3(_,_,B,_,t).
involved(C,t) :- event3(_,_,_,C,t).
involved(A,t) :- event4(_,A,_,_,_,t). involved(B,t) :- event4(_,_,B,_,_,t).
involved(C,t) :- event4(_,_,_,C,_,t). involved(D,t) :- event4(_,_,_,_,D,t).

% the initiator of each beat, by the first-parameter convention
actor(A,t) :- event1(_,A,t).       actor(A,t) :- event2(_,A,_,t).
actor(A,t) :- event3(_,A,_,_,t).   actor(A,t) :- event4(_,A,_,_,_,t).

holds1(N,A,t)   :- holds(variable((N,A)),   value(variable((N,A)),true),   t).
holds2(N,A,B,t) :- holds(variable((N,A,B)), value(variable((N,A,B)),true), t).

% the arity canary: an action outside the event1..event4 schema (a
% nullary action, or one of five or more arguments) reifies to nothing
% -- no eventName, no actor, no involved -- and would silently escape
% every family's judgment. The engine refuses to tell what it cannot
% see; widen the schema before widening a domain past arity 4
:- occurs(_,t), not eventName(_,t).
