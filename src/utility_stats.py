"""Infer country utilities from GDELT behavior — revealed preference.

Countries' utilities cannot be observed, but their choices can: given
the state a country was in and the menu of moves it could have made,
the moves it actually made reveal what it values (a discrete-choice /
inverse-reinforcement-learning read). UtilityEstimator runs the
pipeline:

1. STATES: classify each historical window with the same instrument
   that grounds tasks (GdeltGrounder.dyad_relations).
2. MENUS + DELTAS: parse the domain and compute, per action, the
   INITIATOR's feature-delta vector (what the move does to the mover's
   own utility features) — extracted from the PDDL effects so it stays
   in sync with the domain. The rival_economy delta counts economy
   losses of parameters the preconditions prove hostile-or-worse with
   the actor (rivalry-set changes from de-escalation are ignored — a
   documented approximation of utility.lp's exact sum).
3. CHOICES: decode the window's events into model actions — the CAMEO
   root names the family, the classified state disambiguates it (root
   19 on a hostile adjacent dyad is a skirmish; on a warring dyad an
   offensive). Events the state-guarded menu cannot explain are
   skipped and counted. Observation weights are normalized per
   dyad-window, so coverage volume does not impersonate preference —
   the fit sees "given it acted there, what did it choose".
4. FIT: multinomial logit, P(action) ~ exp(W_c . delta), with
   W_c = global + country offset, L2-shrunk toward an analyst PRIOR
   profile: the prior is the belief, data moves each weight only
   where it has evidence. Countries with little data keep the prior.

Fitted ln-odds convert to surprise units (x 100*log10(e) ~ 43.4), so
the emitted weights are calibrated for --utilities with
--utility-scale 1: the irrationality term becomes the log-likelihood
of this behavioral model, not a hand-tuned knob.

Estimate on windows that end before any window you generate or
backtest for, or the weights are fitted to the weeks being scored.
"""

import argparse
import json
import math
import os
from datetime import date

from unified_planning.io import PDDLReader

from globals import CAMEO_V12
from gdelt_grounding import GdeltGrounder


class UtilityEstimator:
    """One estimation request: a pool, a window count and a prior in;
    fitted utility weights out (call estimate(), then weights() /
    report()). The feature vocabulary, the decoder's menu policy and
    the fit hyper-parameters are class attributes, so a variant
    analysis — an extra feature, different menu guards, a stickier
    prior — is a subclass overriding an attribute or a method, not a
    copy of the module."""

    # the utility feature vocabulary — must mirror utility.lp
    FEATURES = ('economy', 'partners', 'allied', 'tense_dyad',
                'hostile_dyad', 'war_dyad', 'sanctioned', 'threatened',
                'unrest', 'rival_economy')
    LADDER_FEATURE = {'tense': 'tense_dyad', 'hostile': 'hostile_dyad',
                      'in-conflict': 'war_dyad'}
    UNREST = ('discontent', 'protesting', 'uprising')

    SCALE = 100 * math.log10(math.e)   # ln-odds -> surprise units (~43.4)

    # fit hyper-parameters (the shrink is the prior's stickiness)
    SHRINK = 1.0
    LEARNING_RATE = 0.5
    ITERATIONS = 300

    # the grounder whose classifier and adjacency table key the
    # decoding (subclass it there, pass the subclass here)
    GROUNDER = GdeltGrounder

    def __init__(self, countries=None, weeks=13, days=7, as_of=None,
                 domain=None, prior=None):
        """countries: the estimation pool (ISO-3/names; default: every
        country the grounder can name). prior: the analyst profile in
        SURPRISE units, {feature: weight} (a --utilities file's
        'default' entry). domain: the PDDL whose actions define menus
        and deltas (default: the live model)."""
        self.countries = ([self.GROUNDER.to_code(c) for c in countries]
                          if countries else sorted(self.GROUNDER.COUNTRY_NAMES))
        self.weeks = weeks
        self.days = days
        self.as_of = date.fromisoformat(as_of) if isinstance(as_of, str) else as_of
        domain = domain or os.path.join(CAMEO_V12, 'domain.pddl')
        with open(domain) as f:
            self.profiles = self.action_profiles(
                PDDLReader().parse_problem_string(f.read(), None))
        self.prior_ln = {f: w / self.SCALE for f, w in (prior or {}).items()}
        # populated by estimate()
        self.observations = []
        self.skipped = 0
        self.fitted_ln = {}
        self.global_ln = {}

    # --- feature deltas from the domain --------------------------------

    def _rival_params(self, action):
        """Parameters the preconditions prove hostile-or-worse with
        the actor (positive hostile/in-conflict literals, actor-first)."""
        actor = action.parameters[0].name
        rivals = set()

        def walk(node):
            if node.is_fluent_exp():
                if node.fluent().name in ('hostile', 'in-conflict'):
                    args = node.args
                    if (args[0].is_parameter_exp()
                            and args[0].parameter().name == actor
                            and args[1].is_parameter_exp()):
                        rivals.add(args[1].parameter().name)
                return
            if node.is_not():
                return
            for child in node.args:
                walk(child)

        for pre in action.preconditions:
            walk(pre)
        return rivals

    def action_profiles(self, task):
        """Per lifted action: the INITIATOR's feature-delta vector,
        {action name: {feature: int delta}}. Conventions: the actor is
        the first parameter (the same convention the news pricing and
        utility.lp use — actions with a group-typed first parameter
        are population moves and are skipped); symmetric fluents are
        counted actor-first only; zero-delta features are omitted."""
        profiles = {}
        for a in task.actions:
            if not a.parameters or a.parameters[0].type.name != 'country':
                continue
            actor = a.parameters[0].name
            rivals = self._rival_params(a)
            delta = {}

            def bump(feature, d):
                if d:
                    delta[feature] = delta.get(feature, 0) + d

            for eff in a.effects:
                name = eff.fluent.fluent().name
                args = [arg.parameter().name if arg.is_parameter_exp() else None
                        for arg in eff.fluent.args]
                if eff.kind.name in ('INCREASE', 'DECREASE'):
                    d = int(eff.value.constant_value())
                    d = d if eff.kind.name == 'INCREASE' else -d
                    if name == 'economy':
                        if args[0] == actor:
                            bump('economy', d)
                        elif args[0] in rivals:
                            bump('rival_economy', d)
                    continue
                sign = 1 if eff.value.is_true() else -1
                if name in ('partners', 'allied') and args[0] == actor:
                    bump(name, sign)
                elif name in self.LADDER_FEATURE and args[0] == actor:
                    bump(self.LADDER_FEATURE[name], sign)
                elif name == 'sanctions' and len(args) > 1 and args[1] == actor:
                    bump('sanctioned', sign)
                elif name == 'mobilized' and len(args) > 1 and args[1] == actor:
                    bump('threatened', sign)
                elif name in self.UNREST and len(args) > 1 and args[1] == actor:
                    bump('unrest', sign)
            profiles[a.name] = delta
        return profiles

    # --- decoding observed events into choices --------------------------

    def menu_for(self, level, has_talks, has_partners, adjacent):
        """The decodable dyadic moves available at a state, {action:
        CAMEO root}. State-level guards only — static gates
        (revisionist, major-power, mobilized) are deliberately
        ignored: observed behavior outruns the toy gates, and the menu
        should reflect what the actor visibly chose among. The
        subclass override point for a different decoding policy."""
        menu = {}
        if level == 'neutral':
            menu['demand'] = '10'
            if not has_partners:
                menu['forge-ties'] = '06'
                menu['provide-aid'] = '07'
        elif level == 'tense':
            menu['threaten'] = '13'
            menu['consult'] = '04'
            if has_talks:
                menu['negotiate'] = '05'
                menu['expel-diplomats'] = '16'
        elif level == 'hostile':
            menu['impose-sanctions'] = '17'
            if adjacent:
                menu['skirmish'] = '19'
            if has_talks:
                menu['deescalate'] = '08'
        elif level == 'in-conflict':
            menu['offensive'] = '19'
            if has_talks:
                menu['ceasefire'] = '08'
        return menu

    def decode_week(self, state, counts):
        """One window's dyadic events as choice observations:
        [(actor, chosen action, [menu actions], weight)]. state is
        (ladder {sorted pair: level}, talks pairs, partners pairs) —
        dyad_relations' output, canonicalized; counts is
        event_frequencies' {(a, b, root): n}. Weights are the
        decodable count shares per (actor, target) —
        coverage-normalized. Returns (observations, skipped events)."""
        ladder, talks, partners = state
        talks = {tuple(sorted(p)) for p in talks}
        partners = {tuple(sorted(p)) for p in partners}

        by_pair = {}
        for (a, b, root), n in counts.items():
            if a != b:
                pair_roots = by_pair.setdefault((a, b), {})
                pair_roots[root] = pair_roots.get(root, 0) + n

        observations, skipped = [], 0
        for (a, b), roots in sorted(by_pair.items()):
            pair = tuple(sorted((a, b)))
            level = ladder.get(pair)
            if level is None:
                skipped += sum(roots.values())
                continue
            menu = self.menu_for(level, pair in talks, pair in partners,
                                 frozenset(pair) in self.GROUNDER.ADJACENT)
            root_to_action = {root: act for act, root in menu.items()}
            matched = {root: n for root, n in roots.items()
                       if root in root_to_action}
            skipped += sum(n for root, n in roots.items()
                           if root not in root_to_action)
            total = sum(matched.values())
            if not total or len(menu) < 2:
                continue
            for root, n in sorted(matched.items()):
                observations.append((a, root_to_action[root],
                                     sorted(menu), n / total))
        return observations, skipped

    # --- the fit ---------------------------------------------------------

    def fit(self, observations):
        """Multinomial logit by gradient ascent: W_c = global +
        offset_c, the global L2-shrunk toward the prior, the offsets
        toward zero. Returns ({country: {feature: ln-odds}}, global
        {feature: ln-odds})."""
        features = self.FEATURES
        vec = lambda name: [self.profiles.get(name, {}).get(f, 0)
                            for f in features]
        countries = sorted({c for c, _, _, _ in observations})
        g = [self.prior_ln.get(f, 0.0) for f in features]
        offsets = {c: [0.0] * len(features) for c in countries}
        volume = {c: max(sum(w for cc, _, _, w in observations if cc == c),
                         1.0) for c in countries}
        total = max(sum(w for _, _, _, w in observations), 1.0)

        for _ in range(self.ITERATIONS):
            grad_g = [0.0] * len(features)
            grad_o = {c: [0.0] * len(features) for c in countries}
            for c, chosen, menu, weight in observations:
                w = [g[i] + offsets[c][i] for i in range(len(features))]
                deltas = [vec(m) for m in menu]
                scores = [sum(w[i] * d[i] for i in range(len(features)))
                          for d in deltas]
                top = max(scores)
                exps = [math.exp(s - top) for s in scores]
                z = sum(exps)
                expected = [sum(exps[k] * deltas[k][i]
                                for k in range(len(menu))) / z
                            for i in range(len(features))]
                chosen_d = vec(chosen)
                for i in range(len(features)):
                    push = weight * (chosen_d[i] - expected[i])
                    grad_g[i] += push
                    grad_o[c][i] += push
            for i in range(len(features)):
                reg = self.SHRINK * (g[i] - self.prior_ln.get(features[i], 0.0))
                g[i] += self.LEARNING_RATE * (grad_g[i] / total - reg)
            for c in countries:
                for i in range(len(features)):
                    offsets[c][i] += self.LEARNING_RATE * (
                        grad_o[c][i] / volume[c]
                        - self.SHRINK * offsets[c][i])

        fitted = {c: {features[i]: g[i] + offsets[c][i]
                      for i in range(len(features))} for c in countries}
        return fitted, {features[i]: g[i] for i in range(len(features))}

    # --- the estimation run ----------------------------------------------

    def estimate(self):
        """Walk the windows (the grounder's shared iterator), decode
        the choices, fit the weights. Returns self (results in
        weights() / report())."""
        self.observations, self.skipped = [], 0
        for day, grounder in self.GROUNDER.windows(
                self.countries, self.weeks, self.days, self.as_of):
            print(f'== {day} ==')
            ladder, talks, partners = grounder.dyad_relations()
            state = ({tuple(sorted(p)): l for p, l in ladder.items()},
                     talks, partners)
            obs, skip = self.decode_week(state,
                                         grounder.event_frequencies())
            self.observations += obs
            self.skipped += skip
        self.fitted_ln, self.global_ln = self.fit(self.observations)
        return self

    def weights(self):
        """The fitted weights in surprise units, --utilities-ready:
        {'default': the pooled profile, plus one entry per observed
        country}. Use with --utility-scale 1 (calibrated)."""
        out = {'default': {f: round(w * self.SCALE)
                           for f, w in self.global_ln.items()
                           if round(w * self.SCALE)}}
        for c, weights in sorted(self.fitted_ln.items()):
            out[c] = {f: round(w * self.SCALE)
                      for f, w in weights.items() if round(w * self.SCALE)}
        return out

    def report(self):
        """The fit report: data volumes, undecodable share, and each
        country's largest weight movements off the pooled profile."""
        out = self.weights()
        volumes = {}
        for c, _, _, w in self.observations:
            volumes[c] = volumes.get(c, 0.0) + w
        lines = [f'observations: '
                 f'{sum(w for _, _, _, w in self.observations):.0f} '
                 f'weighted choice-shares; skipped (undecodable): '
                 f'{self.skipped} events']
        for c in sorted(volumes, key=volumes.get, reverse=True):
            moved = {f: out.get(c, {}).get(f, 0) - out['default'].get(f, 0)
                     for f in self.FEATURES}
            top = sorted(moved.items(), key=lambda kv: -abs(kv[1]))[:3]
            shifts = ', '.join(f'{f} {d:+d}' for f, d in top if d)
            lines.append(f'{c:>4} (n={volumes[c]:.1f}): {shifts or "at the pooled profile"}')
        return '\n'.join(lines)


def main(args):
    prior = {}
    if args.prior:
        with open(args.prior) as f:
            prior = json.load(f).get('default', {})
    estimator = UtilityEstimator(countries=args.gdelt, weeks=args.weeks,
                                 days=args.days, as_of=args.as_of,
                                 domain=args.domain, prior=prior)
    estimator.SHRINK = args.shrink
    estimator.estimate()
    with open(args.out, 'w') as f:
        json.dump(estimator.weights(), f, indent=2)
    print('== fit ==')
    print(estimator.report())
    print(f'written to {args.out} — use with --utilities and '
          f'--utility-scale 1 (the weights are surprise-calibrated)')


if __name__ == '__main__':
    p = argparse.ArgumentParser(
        description='Infer country utility weights from observed GDELT '
                    'choices (revealed preference), shrunk toward an '
                    'analyst prior.')
    p.add_argument('--gdelt', nargs='+', metavar='COUNTRY',
                   help='the estimation pool (default: every country the '
                        'grounder can name)')
    p.add_argument('--weeks', type=int, default=13,
                   help='number of windows to pool (default 13)')
    p.add_argument('--days', type=int, default=7,
                   help='window length in days (default 7)')
    p.add_argument('--as-of', metavar='YYYY-MM-DD',
                   help='the LAST window end (default: today); keep it '
                        'before any window you generate for')
    p.add_argument('--domain', default=os.path.join(CAMEO_V12, 'domain.pddl'),
                   help='domain whose actions define menus and deltas '
                        '(default: the live model)')
    p.add_argument('--prior', default=os.path.join(
                       os.path.dirname(os.path.abspath(__file__)),
                       'utilities-example.json'),
                   help='analyst profile the fit is shrunk toward '
                        '(default: utilities-example.json)')
    p.add_argument('--shrink', type=float, default=1.0,
                   help='L2 shrinkage toward the prior (default 1.0; '
                        'higher trusts the prior more)')
    p.add_argument('--out', default='utilities-fitted.json',
                   help='output path (default: utilities-fitted.json)')
    main(p.parse_args())
