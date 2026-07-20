%% defaults.lp — the standing run configuration, as facts.
%%
%% WHAT IT DOES: every solve asks the full question by default — the
%% solver ELECTS the focal country (electFocal), the story shifts
%% the focal ladder with as many countries as the world admits
%% (maximizeLadderShifts — breadth, lexicographic, the top of the
%% stack), told in as few beats as carry it (tightestTelling —
%% priority 1: every beat buys breadth, satisfies a shape, or
%% scaffolds one that does), all four narrative shapes constrain
%% the story, and the realism floors stand — per beat, and jointly
%% (the surplus envelope below). With utilities on, the rational-
%% actor gates stand too: unrecovered self-harm past the cap is
%% out, and the history prices (backdown, diversion, unanswered
%% aggression) join the priority-0 ledger. The engine generates a
%% REALISTIC scenario and deliberately attaches no probability to
%% it: the record and the archive gate what any beat may tell
%% (realism.lp's envelope), and structure — breadth, tightness,
%% shapes, justification — picks the story among the admissible.
%% Encoding-level configuration, so the product needs no flags; a
%% focalCountry/1 fact added here would satisfy the election's
%% exactly-one choice, so naming beats electing.

electFocal.
maximizeLadderShifts.
tightestTelling.
% shape("escalation").
% shape("crisis_diplomacy").
shape("multi_theater").
shape("plot").

% the realism floor: a beat whose smoothed share prices above this
% is out. 300 against a bare weekly record (prunes only event classes
% never observed on very heavily observed pairs — share < 1/1000);
% one notch looser under informed priors, whose honest tails run
% deeper — an attack-from-neutral base rate prices ~400 and must
% survive. @blend floors the prior share at 1e-5 (= 500), so under
% priors the floor prunes only blends the week's pair evidence
% actively contradicts. (Conditional rules, not facts: the
% constraint fires per surpriseMax fact, so the TIGHTEST bound
% always wins — a second fact could only tighten, never relax)
surpriseMax(300) :- not hasPriors.
surpriseMax(500) :- hasPriors.

% the pair-history floor: a beat whose class the acting pair's own
% archive record refutes is out. At 200 with smoothing 50 (the
% gate's own constant), a pair needs ~120 reported events before
% absence starts to convict, one or two stray codings on a deep
% record do not acquit (2 of 400 still prunes), and ~1.5% of the
% pair's reporting does. Same conditional-rule idiom as above: the
% tightest bound wins
pairFloor(200) :- hasPairHist.

% ...and the rare-class exception: threats of FORCE ('13f', the
% severity split). Their share of a dyad's reporting is ~0.5% on
% threatening and non-threatening pairs alike — Russia's 78 archived
% force threats at the United States dilute in its 16k-event record
% to the same share as Israel's 4 stray codings in its 786-event
% China record — so the share floor cannot separate them and is
% relaxed to 400 for the class (only catastrophic absence on a huge
% record still convicts by share; a rootFloor REPLACES the standing
% floor for its class). What separates them is the COUNT: on a
% well-reported pair (500+ archived events) the class needs a real
% history (10+ occurrences) or the beat is out; thin pairs stay
% innocent. The archive splits cleanly: the routine threat dyads run
% 78+ (RUS-USA 78, USA-CHN 92, RUS-UKR 669, CHN-IRN 95 — this
% window's world really does carry Beijing-Tehran threat rhetoric)
% while the noise cluster tops out at 18 (CHN-ISR 11, ISR-RUS 13,
% CHN-RUS 18 — each of which licensed a wild story threat at a
% floor of 10). 25 sits in the gap
rootFloor("13f", 400) :- hasPairHist.
histMin("13f", 25, 500) :- hasPairHist.

% the joint envelope: the floors judge each beat ALONE, so a story of
% beats each just under the floor passes while being jointly wild.
% Every told beat's price in excess of the baseline sums, and the sum
% may not top the slack. Calibration: one beat at the very floor
% still fits alone (500 - 350 = 150 — the rare-but-forced attack
% survives, but then every other beat must price ordinary), while
% five beats at 290 against the bare record (surplus 450) are out.
% (A second base fact would double-count surplus — like the floors,
% extra facts only tighten)
surpriseBase(200) :- not hasPriors.
surpriseBase(350) :- hasPriors.
surpriseSlack(150).

% the irrationality cap (utility.lp — priced with the weights, so
% inert without them): self-harm is priced, not forbidden — up to
% here. A beat that costs its own initiator more than this and is
% never recovered by the window's edge (the campaign judgment) is
% out, whatever breadth it buys. In the estimator's surprise units:
% roughly two war-dyad entries and change. Same per-fact idiom as
% the floors: the tightest bound wins
irrationalityMax(100).

% the rational-actor prices the estimator cannot learn — they price
% the story's HISTORY, where revealed preference sees only state
% deltas — so the analyst sets them here; utility.lp merges them
% into each country's profile like any learned weight, and a
% countryWeight/3 fact overrides per country.
% Backing down — de-escalating a dyad the actor itself escalated —
% costs standing (NEGATIVE, a cost, like hostile_dyad: the audience
% cost that keeps standoffs from rationally collapsing at once)...
backdownWeight(-20).
% ...diversion pays: while a country's own street is in unrest, an
% external rival-or-worse dyad relieves the pressure (positive, and
% held under the unrest weight itself, so fomenting one's own
% unrest never pays)...
diversionWeight(10).
% ...and a war act told against a country and never answered by the
% window's edge prices the victim's silence (absorbing is sometimes
% the move: priced, never forbidden)
unansweredWeight(40).
