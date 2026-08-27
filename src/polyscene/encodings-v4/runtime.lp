#script (python)
import re
from clingo.symbol import String, SymbolType

def base(name):
    return String(re.sub(r'_[0-9]+$', '', name.string))

def q(name):
    return String(name.string.replace('-', '_'))

def pddl(term):
    s = (term.string if term.type == SymbolType.String
         else term.arguments[0].string)
    return String(s.replace('_', '-'))

def main(prg):
    from clingo import Function, Number
    h = prg.get_const('horizon').number
    prg.ground([('base', []), ('check', [Number(h)])]
               + [('step', [Number(t)]) for t in range(1, h + 1)])
    prg.assign_external(Function('query', [Number(h)]), True)
    prg.solve()
#end.
