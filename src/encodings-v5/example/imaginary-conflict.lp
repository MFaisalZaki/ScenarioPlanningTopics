%% imaginary_instance.lp -- three invented countries and their standing
%% situation. The generic action schemas (imaginary_schemas.lp) are the
%% real compiled cameo domain; only this instance is invented.

#const horizon = 6.

%% the countries and their publics
has(constant("aterra"),     type("country")).
has(constant("borel"),      type("country")).
has(constant("cyra"),       type("country")).
has(constant("aterra_pop"), type("group")).
has(constant("borel_pop"),  type("group")).
has(constant("cyra_pop"),   type("group")).
constant(constant("aterra")).     constant(constant("borel")).     constant(constant("cyra")).
constant(constant("aterra_pop")). constant(constant("borel_pop")). constant(constant("cyra_pop")).

%% each public belongs to its country
initialState(variable(("population_of",constant("aterra_pop"),constant("aterra"))), value(variable(("population_of",constant("aterra_pop"),constant("aterra"))), true)).
initialState(variable(("population_of",constant("borel_pop"),constant("borel"))),   value(variable(("population_of",constant("borel_pop"),constant("borel"))), true)).
initialState(variable(("population_of",constant("cyra_pop"),constant("cyra"))),     value(variable(("population_of",constant("cyra_pop"),constant("cyra"))), true)).

%% the standing situation:
%%  - Aterra and Borel are hostile neighbours; Aterra sanctions Borel
%%  - Cyra is a major power, a trading partner of Borel and its neighbour
%%  - Borel's public is restive under the sanctions
%%  - Aterra and Cyra are the strong economies; Borel is squeezed
initialState(variable(("hostile",constant("aterra"),constant("borel"))), value(variable(("hostile",constant("aterra"),constant("borel"))), true)).
initialState(variable(("hostile",constant("borel"),constant("aterra"))), value(variable(("hostile",constant("borel"),constant("aterra"))), true)).
initialState(variable(("adjacent",constant("aterra"),constant("borel"))), value(variable(("adjacent",constant("aterra"),constant("borel"))), true)).
initialState(variable(("adjacent",constant("borel"),constant("aterra"))), value(variable(("adjacent",constant("borel"),constant("aterra"))), true)).
initialState(variable(("sanctions",constant("aterra"),constant("borel"))), value(variable(("sanctions",constant("aterra"),constant("borel"))), true)).
initialState(variable(("partners",constant("cyra"),constant("borel"))), value(variable(("partners",constant("cyra"),constant("borel"))), true)).
initialState(variable(("partners",constant("borel"),constant("cyra"))), value(variable(("partners",constant("borel"),constant("cyra"))), true)).
initialState(variable(("partners",constant("cyra"),constant("aterra"))), value(variable(("partners",constant("cyra"),constant("aterra"))), true)).
initialState(variable(("partners",constant("aterra"),constant("cyra"))), value(variable(("partners",constant("aterra"),constant("cyra"))), true)).
initialState(variable(("adjacent",constant("cyra"),constant("borel"))), value(variable(("adjacent",constant("cyra"),constant("borel"))), true)).
initialState(variable(("adjacent",constant("borel"),constant("cyra"))), value(variable(("adjacent",constant("borel"),constant("cyra"))), true)).
initialState(variable(("major_power",constant("cyra"))), value(variable(("major_power",constant("cyra"))), true)).
initialState(variable(("major_power",constant("aterra"))), value(variable(("major_power",constant("aterra"))), true)).
initialState(variable(("revisionist",constant("aterra"))), value(variable(("revisionist",constant("aterra"))), true)).
initialState(variable(("discontent",constant("borel_pop"),constant("borel"))), value(variable(("discontent",constant("borel_pop"),constant("borel"))), true)).
initialState(variable(("economy",constant("aterra"))), value(variable(("economy",constant("aterra"))), 7)).
initialState(variable(("economy",constant("borel"))),  value(variable(("economy",constant("borel"))),  2)).
initialState(variable(("economy",constant("cyra"))),   value(variable(("economy",constant("cyra"))),   8)).

%% what each side plays for: Borel wants the sanctions gone; Aterra wants a
%% concession on the table (its standing demand met)
motive(constant("borel"),  variable(("sanctions",constant("aterra"),constant("borel"))), -6).
motive(constant("aterra"), variable(("partners",constant("aterra"),constant("borel"))), 5).

%% the archive's own churn (bounds a story's net drift)
driftRate(75, 375).

%% roles: it is Aterra's quarter, with Borel opposite. Cyra is the third
%% party the story may cast as mediator or backer.
focalCountry(constant("aterra")).
antagonistCountry(constant("borel")).
