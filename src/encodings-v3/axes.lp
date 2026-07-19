%% axes.lp -- USER CONFIGURATION for the portfolio.
%% pole(Axis, Pole, Descriptor, State): pole is covered if some selected
%% member has that descriptor state; several rows per pole act as OR.

portfolio_size(4).

% Axis 1: fate of the Russia-Ukraine war at horizon
pole(ruua_war, settled, war(constant("russia"),constant("ukraine")), settled).
pole(ruua_war, ongoing, war(constant("russia"),constant("ukraine")), ongoing).

% Axis 2: does organized violence spread beyond the initial war?
pole(scope_ax, contained, scope, contained).
pole(scope_ax, spread,    scope, spread).

% Axis 3: peak intensity of the story
pole(heat, hot,  peak, 4).
pole(heat, cool, peak, 0).
pole(heat, cool, peak, 1).
pole(heat, cool, peak, 2).

% Optional: force all-different plot archetypes on a focal actor's economy:
% distinct_on(econ(constant("russia"))).

% Optional predetermined element (Wack), enforced during generation:
% predet(order, intact).
