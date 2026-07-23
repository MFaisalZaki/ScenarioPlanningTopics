%% shapes.lp -- shared derived vocabulary over the interface.
%%
%% Neutral shapes that several concern modules and the topic file read:
%% the ladder's top rung (maxIntensity), symmetric pair-contact memory
%% (interacted/recentlyInteracted), the serious-coercion and campaign
%% shapes, and stance motion (downshift/upshift). No charge, no
%% objective -- just vocabulary that would otherwise be duplicated
%% across realism.lp, roles.lp and the topic.
%%
%% Reads the interface (actionIntensity, directed, actionIntensity,
%% stanceAt, agent) and reification (involved). Depends on tuning.lp
%% (contact_window, serious_intensity).

%% ========================================================================
#program base.

% the ladder's top rung, from the interface's own facts
maxIntensity(M) :- M = #max{ L : actionIntensity(_,L) }, actionIntensity(_,M).

%% ========================================================================
#program step(t).

% symmetric pair-interaction memory over a short window
interacted(S,T,t) :- involved(S,t), involved(T,t), S != T, agent(S), agent(T).
recentlyInteracted(S,T,t) :- interacted(S,T,TT), TT < t, TT >= t-contact_window.

% serious coercion, and the campaign shape: a second serious move on
% the same pair
coerciveBeat(S,T,t) :- directed(C,S,T,t), actionIntensity(C,L),
                       L >= serious_intensity.
campaign(S,T,t) :- coerciveBeat(S,T,t), coerciveBeat(S,T,TT), TT < t.

% stance motion, where the domain ranks the pair's standing relation
downshift(S,T,t) :- stanceAt(S,T,R1,t-1), stanceAt(S,T,R2,t), R2 < R1.
upshift(S,T,t)   :- stanceAt(S,T,R1,t-1), stanceAt(S,T,R2,t), R2 > R1.
