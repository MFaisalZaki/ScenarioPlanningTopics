"""The record, as tables: how ordinary each kind of move is.

`ACTION_RATE` is the novelty family's input — the weight the engine
charges a beat purely for being the KIND of thing it is. 1 is the
commonest thing in the record; 8 is the rarest the scale runs to.

The numbers below are shaped by the two archives this topic is built to
be grounded in, and the shape is the point rather than the exact values:

  IMF iMaPP (Alam et al.) records macroprudential policy actions
  monthly, per instrument, for ~190 economies from 1990. Tightening and
  loosening actions across the 17 instrument categories run to many
  thousands. Adjusting a capital buffer or a loan-to-value limit is one
  of the commonest things a financial authority does — so those classes
  price at 1 and 2.

  Laeven & Valencia's systemic banking crises database records ~150
  systemic banking crises over roughly half a century, together with the
  interventions each drew: liquidity support, blanket guarantees,
  deposit freezes, nationalizations, restructurings. Deposit freezes in
  particular are rare enough to be nameable one by one — so those
  classes price at 6 and 7.

Read the two halves of the table against each other, because the
contrast is the whole content of the novelty family here: **routine
macroprudential adjustment is the ordinary weather of financial policy;
a deposit freeze is a once-a-decade event.** A story that reaches for
the rare instruments spends its whole novelty budget doing it, and the
budget is what stops every telling from being a catastrophe.

Replacing this table with counts read from the two databases is the
single change that turns the topic from calibrated-by-hand to
calibrated-from-the-archive. It is one dict.
"""

ACTION_RATE = {
    # ---- [iMaPP] macroprudential policy: the ordinary weather --------
    'tighten-capital':        1,
    'tighten-borrower':       1,
    'tighten-liquidity':      2,
    'loosen-borrower':        2,
    'tighten-fx':             3,
    'release-capital':        3,

    # ---- [CB] monetary and FX policy ---------------------------------
    'hike-rate':              1,
    'cut-rate':               1,
    'intervene-fx':           3,
    'provide-liquidity':      3,
    'devalue':                5,

    # ---- the market's register ---------------------------------------
    'reprice':                1,
    'reprice-calm':           1,
    'resume-lending':         2,
    'reprice-peer':           3,
    'sudden-stop':            4,
    'restore-access':         4,
    'attack-peg':             5,
    'run-on-banks':           6,
    'cut-off':                7,

    # ---- the sovereign against its creditors -------------------------
    'honour-debt':            2,
    'impose-controls':        5,
    'lift-controls':          5,
    'restructure-debt':       6,
    'restructure-preemptive': 6,
    'default-on-debt':        7,

    # ---- [LV] the crisis-response taxonomy: rare by construction -----
    'request-program':        3,
    'comply-conditionality':  3,
    'grant-program':          4,
    'exit-program':           4,
    'resolve-crisis':         4,
    'recapitalize':           5,
    'recapitalize-tight':     5,
    'guarantee-deposits':     6,
    'guarantee-deposits-tight': 6,
    'nationalize':            6,
    'freeze-deposits':        7,
    'unfreeze-deposits':      7,

    # ---- third parties ------------------------------------------------
    'open-swap-line':         4,
    'extend-bilateral':       4,
    'close-swap-line':        6,
}
