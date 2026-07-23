%% consequence.lp -- the outcome objectives: stakes, breadth, cast.
%%
%% What the finished world is worth, all judged whole at the queried
%% horizon: the stakes each actor plays for (@2), how much of the world
%% moved (breadth @1), and who was really IN the story (cast @2). Also
%% protagonistMoved -- breadth demoted to the world tier for the
%% protagonist's own counterparts (@1).
%%
%% Reads the interface (motive, directed, protagonist, agent),
%% reification (holds2, holds via the planner) and chain (grounded,
%% supports -- cast membership is defined through them). All rules are
%% whole-story properties, so all are query-gated in check(t).

%% ========================================================================
#program check(t).

% --- the objective stack -----------------------------------------------------

% stakes: first serve what the cast is playing for -- each actor's
% motive score of the closing state
#maximize { W@2,C,V : query(t), motive(C,V,W), W > 0, holds(V,value(V,true),t) ;
           -W@2,C,V : query(t), motive(C,V,W), W < 0, not holds(V,value(V,true),t) }.

% breadth: among equally-motivated stories prefer the one that leaves
% the most of the world changed (quantifies over ALL dyadic fluents
% via the reification schema, never by name)
relationShifted(R,S,T) :- query(t), holds2(R,S,T,t), not holds2(R,S,T,0).
relationShifted(R,S,T) :- query(t), holds2(R,S,T,0), not holds2(R,S,T,t).
#maximize { 1@1,R,S,T : relationShifted(R,S,T) }.

% the cast: an actor is IN the story when it acts in a beat the plot
% runs through; participation, not presence -- the bid pays only for
% acting WITH a counterpart (a directed beat)
inPlot(TT)    :- query(t), grounded(TT).
inPlot(TT)    :- query(t), supports(TT,_).
castMember(C) :- query(t), directed(_,C,_,TT), inPlot(TT).
#maximize { 8@2,C : castMember(C) }.

% breadth, demoted to the world tier: among equally deep tellings,
% still prefer the window that moved more counterparts
protagonistMoved(B) :- query(t), protagonist(F), relationShifted(R,F,B),
                       agent(B), B != F.
protagonistMoved(B) :- query(t), protagonist(F), relationShifted(R,B,F),
                       agent(B), B != F.
#maximize { 1@1,B : protagonistMoved(B) }.

#show protagonistMoved/1.
