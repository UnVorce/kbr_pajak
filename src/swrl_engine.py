# -*- coding: utf-8 -*-
"""Engine Eksekusi SWRL W3C + Built-ins (`swrlb:*`) & Orkestrator Hybrid HermiT.

Mengapa arsitektur dua-fase fixpoint (HermiT SROIQ(D) + W3C SWRL Built-in Reasoner):
1. HermiT memvalidasi konsistensi OWL 2 SROIQ(D) penuh (AllDisjoint, OneOf,
   QualifiedCardinality, PropertyChain, Transitive, ConstrainedDatatype) dan
   menjalankan aturan SWRL non-built-in, namun HermiT menolak atom `swrlb:*`
   (`IllegalArgumentException: built-in atoms are not supported yet`).
2. Pellet 2.3.1 bawaan owlready2 gagal di OpenJDK 21 (`UnsupportedClassVersionError`
   pada Jena) dan mengalami kegagalan klasifikasi pada TBox ConstrainedDatatype.
3. Engine ini membaca langsung aksioma `swrl:Imp` dan `swrlb:*` dari graf OWL
   (tanpa hardcode rumus pajak di Python), mengeksekusinya secara forward-chaining
   hingga fixpoint, mematerialisasikan triple hasil komputasi ke dalam `World`,
   lalu menjalankan ulang HermiT bila ada fakta baru yang memicu klasifikasi kelas.
"""
from __future__ import annotations

import math
import operator
import re
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional, Set, Tuple

from owlready2 import (
    BuiltinAtom,
    ClassAtom,
    DataRangeAtom,
    DatavaluedPropertyAtom,
    DifferentIndividualsAtom,
    FunctionalProperty,
    Imp,
    IndividualPropertyAtom,
    SameIndividualAtom,
    Thing,
    ThingClass,
    Variable,
    World,
    destroy_entity,
    sync_reasoner_hermit,
)

# ---------------------------------------------------------------------------
# Implementasi W3C SWRL Built-ins (`http://www.w3.org/2003/11/swrlb#*`)
# ---------------------------------------------------------------------------

def _as_num(v: Any) -> float:
    if isinstance(v, bool):
        raise TypeError("Boolean bukan numerik")
    if isinstance(v, (int, float)):
        return float(v)
    return float(str(v).strip())


def _as_str(v: Any) -> str:
    return str(v)


def _match_num_type(val: float, args: Tuple[Any, ...]) -> Any:
    if all(isinstance(a, int) and not isinstance(a, bool) for a in args) and float(val).is_integer():
        return int(val)
    return float(val)


def _builtin_equal(a: Any, b: Any) -> bool:
    if (
        isinstance(a, (int, float))
        and isinstance(b, (int, float))
        and not isinstance(a, bool)
        and not isinstance(b, bool)
    ):
        return abs(float(a) - float(b)) <= 1e-6
    return a == b


def _builtin_not_equal(a: Any, b: Any) -> bool:
    return not _builtin_equal(a, b)


def _builtin_cmp(op: Callable[[float, float], bool]) -> Callable[..., bool]:
    def _fn(a: Any, b: Any) -> bool:
        return op(_as_num(a), _as_num(b))
    return _fn


def _builtin_add(out: Any, *args: Any) -> Tuple[bool, Any]:
    total = sum(_as_num(x) for x in args)
    val = _match_num_type(total, args)
    if out is None:
        return True, val
    return _builtin_equal(out, val), out


def _builtin_subtract(out: Any, a: Any, b: Any) -> Tuple[bool, Any]:
    res = _as_num(a) - _as_num(b)
    val = _match_num_type(res, (a, b))
    if out is None:
        return True, val
    return _builtin_equal(out, val), out


def _builtin_multiply(out: Any, *args: Any) -> Tuple[bool, Any]:
    prod = 1.0
    for x in args:
        prod *= _as_num(x)
    val = _match_num_type(prod, args)
    if out is None:
        return True, val
    return _builtin_equal(out, val), out


def _builtin_divide(out: Any, a: Any, b: Any) -> Tuple[bool, Any]:
    denom = _as_num(b)
    if abs(denom) <= 1e-12:
        return False, None
    val = float(_as_num(a) / denom)
    if out is None:
        return True, val
    return _builtin_equal(out, val), out


def _builtin_int_divide(out: Any, a: Any, b: Any) -> Tuple[bool, Any]:
    denom = _as_num(b)
    if abs(denom) <= 1e-12:
        return False, None
    val = int(math.trunc(_as_num(a) / denom))
    if out is None:
        return True, val
    return _builtin_equal(out, val), out


def _builtin_mod(out: Any, a: Any, b: Any) -> Tuple[bool, Any]:
    denom = _as_num(b)
    if abs(denom) <= 1e-12:
        return False, None
    val = _match_num_type(_as_num(a) % denom, (a, b))
    if out is None:
        return True, val
    return _builtin_equal(out, val), out


def _builtin_round(out: Any, a: Any) -> Tuple[bool, Any]:
    val = float(round(_as_num(a), 2))
    if out is None:
        return True, val
    return _builtin_equal(out, val), out


def _builtin_round_half_to_even(out: Any, a: Any, *rest: Any) -> Tuple[bool, Any]:
    digits = int(_as_num(rest[0])) if rest else 0
    val = float(round(_as_num(a), digits))
    if out is None:
        return True, val
    return _builtin_equal(out, val), out


def _builtin_floor(out: Any, a: Any) -> Tuple[bool, Any]:
    val = int(math.floor(_as_num(a)))
    if out is None:
        return True, val
    return _builtin_equal(out, val), out


def _builtin_ceiling(out: Any, a: Any) -> Tuple[bool, Any]:
    val = int(math.ceil(_as_num(a)))
    if out is None:
        return True, val
    return _builtin_equal(out, val), out


def _builtin_abs(out: Any, a: Any) -> Tuple[bool, Any]:
    val = _match_num_type(abs(_as_num(a)), (a,))
    if out is None:
        return True, val
    return _builtin_equal(out, val), out


def _builtin_pow(out: Any, a: Any, b: Any) -> Tuple[bool, Any]:
    val = float(math.pow(_as_num(a), _as_num(b)))
    if out is None:
        return True, val
    return _builtin_equal(out, val), out


def _builtin_unary_minus(out: Any, a: Any) -> Tuple[bool, Any]:
    val = _match_num_type(-_as_num(a), (a,))
    if out is None:
        return True, val
    return _builtin_equal(out, val), out


def _builtin_unary_plus(out: Any, a: Any) -> Tuple[bool, Any]:
    val = _match_num_type(+_as_num(a), (a,))
    if out is None:
        return True, val
    return _builtin_equal(out, val), out


def _builtin_boolean_not(out: Any, a: Any) -> Tuple[bool, Any]:
    val = not bool(a)
    if out is None:
        return True, val
    return bool(out) == val, out


def _builtin_string_concat(out: Any, *args: Any) -> Tuple[bool, Any]:
    val = "".join(_as_str(x) for x in args)
    if out is None:
        return True, val
    return _as_str(out) == val, out


_PREDICATE_BUILTINS: Dict[str, Callable[..., bool]] = {
    "equal": _builtin_equal,
    "notEqual": _builtin_not_equal,
    "lessThan": _builtin_cmp(operator.lt),
    "lessThanOrEqual": _builtin_cmp(operator.le),
    "greaterThan": _builtin_cmp(operator.gt),
    "greaterThanOrEqual": _builtin_cmp(operator.ge),
    "stringEqualIgnoreCase": lambda a, b: _as_str(a).casefold() == _as_str(b).casefold(),
    "contains": lambda a, b: _as_str(b) in _as_str(a),
    "containsIgnoreCase": lambda a, b: _as_str(b).casefold() in _as_str(a).casefold(),
    "startsWith": lambda a, b: _as_str(a).startswith(_as_str(b)),
    "endsWith": lambda a, b: _as_str(a).endswith(_as_str(b)),
    "matches": lambda a, b: bool(re.search(_as_str(b), _as_str(a))),
}

# Functional built-ins: arg[0] adalah output binding variable (spesifikasi W3C SWRLB)
_FUNCTION_BUILTINS: Dict[str, Callable[..., Tuple[bool, Any]]] = {
    "add": _builtin_add,
    "subtract": _builtin_subtract,
    "multiply": _builtin_multiply,
    "divide": _builtin_divide,
    "integerDivide": _builtin_int_divide,
    "mod": _builtin_mod,
    "pow": _builtin_pow,
    "unaryMinus": _builtin_unary_minus,
    "unaryPlus": _builtin_unary_plus,
    "abs": _builtin_abs,
    "round": _builtin_round,
    "roundHalfToEven": _builtin_round_half_to_even,
    "floor": _builtin_floor,
    "ceiling": _builtin_ceiling,
    "booleanNot": _builtin_boolean_not,
    "stringConcat": _builtin_string_concat,
    "stringLength": lambda out, s: (True, len(_as_str(s))) if out is None else (_builtin_equal(out, len(_as_str(s))), out),
    "upperCase": lambda out, s: (True, _as_str(s).upper()) if out is None else (_as_str(out) == _as_str(s).upper(), out),
    "lowerCase": lambda out, s: (True, _as_str(s).lower()) if out is None else (_as_str(out) == _as_str(s).lower(), out),
}


@dataclass
class SWRLRunStats:
    rules_evaluated: int = 0
    builtin_rules_count: int = 0
    firings: int = 0
    triples_added: int = 0
    iterations: int = 0
    hermit_passes: int = 0
    needs_dl_resync: bool = False
    rule_trace: List[str] = field(default_factory=list)


_OWL_DL_TRIGGER_PROPS: Set[str] = {
    "hasPenghasilanKenaPajakTahunan",
    "hasOmzetTahunan",
    "hasNilaiNJOP",
    "hasJumlahKendaraan",
    "hasPersentaseSahamPublik",
    "hasNilaiInvestasi",
    "isUMKM_PP55",
    "isPerseroanTerbuka",
    "berdomisiliDi",
    "memilikiPekerjaan",
    "memilikiPenghasilanFinal",
}


def _rule_has_builtin(rule: Any) -> bool:
    return any(isinstance(atom, BuiltinAtom) for atom in list(rule.body) + list(rule.head))


def _resolve_term(term: Any, env: Dict[str, Any]) -> Tuple[bool, Any]:
    if isinstance(term, Variable):
        vname = term.name
        if vname in env:
            return True, env[vname]
        return False, vname
    return True, term


def _instance_matches_class(ind: Any, cls: ThingClass) -> bool:
    if not isinstance(ind, Thing):
        return False
    return cls in ind.INDIRECT_is_a or cls in ind.is_a


def _get_prop_values(subj: Any, prop: Any) -> List[Any]:
    try:
        val = getattr(subj, prop.python_name)
    except Exception:
        return []
    if val is None:
        return []
    if isinstance(val, list):
        return list(val)
    return [val]


def _set_prop_value(subj: Any, prop: Any, obj: Any, is_data: bool) -> bool:
    """Tambahkan nilai properti ke individu; kembalikan True bila menambah/memperbarui fakta."""
    is_func = FunctionalProperty in prop.is_a
    if is_func:
        cur = getattr(subj, prop.python_name, None)
        if is_data:
            if cur is not None and _builtin_equal(cur, obj):
                return False
            setattr(subj, prop.python_name, obj)
            return True
        if cur is obj:
            return False
        setattr(subj, prop.python_name, obj)
        return True

    cur_list = _get_prop_values(subj, prop)
    if is_data:
        if any(_builtin_equal(x, obj) for x in cur_list):
            return False
    elif obj in cur_list:
        return False
    getattr(subj, prop.python_name).append(obj)
    return True


def _assert_class_membership(subj: Any, cls: ThingClass) -> bool:
    if cls in subj.is_a or cls in subj.INDIRECT_is_a:
        return False
    subj.is_a.append(cls)
    return True


def _atom_priority(atom: Any, env: Dict[str, Any]) -> int:
    if isinstance(atom, ClassAtom):
        bound = isinstance(atom.arguments[0], Variable) and atom.arguments[0].name in env
        return 0 if bound else 2
    if isinstance(atom, (IndividualPropertyAtom, DatavaluedPropertyAtom)):
        a0, a1 = atom.arguments[0], atom.arguments[1]
        b0 = (not isinstance(a0, Variable)) or (a0.name in env)
        b1 = (not isinstance(a1, Variable)) or (a1.name in env)
        if b0 and b1:
            return 0
        if b0 or b1:
            return 1
        return 3
    if isinstance(atom, (SameIndividualAtom, DifferentIndividualsAtom, DataRangeAtom)):
        return 1
    if isinstance(atom, BuiltinAtom):
        bname = str(atom.builtin).split("#")[-1]
        args = list(atom.arguments)
        if bname in _FUNCTION_BUILTINS and args:
            inputs_ready = all((not isinstance(x, Variable)) or (x.name in env) for x in args[1:])
            return 1 if inputs_ready else 5
        inputs_ready = all((not isinstance(x, Variable)) or (x.name in env) for x in args)
        return 1 if inputs_ready else 5
    return 4


def _eval_body(atoms: List[Any], env: Dict[str, Any], world: World) -> List[Dict[str, Any]]:
    if not atoms:
        return [env]

    best_idx = min(range(len(atoms)), key=lambda i: _atom_priority(atoms[i], env))
    atom = atoms[best_idx]
    rest = atoms[:best_idx] + atoms[best_idx + 1 :]
    results: List[Dict[str, Any]] = []

    if isinstance(atom, ClassAtom):
        cls = atom.class_predicate
        term = atom.arguments[0]
        is_bound, val = _resolve_term(term, env)
        if is_bound:
            if _instance_matches_class(val, cls):
                results.extend(_eval_body(rest, env, world))
        else:
            for inst in list(cls.instances(world=world)):
                nenv = dict(env)
                nenv[val] = inst
                results.extend(_eval_body(rest, nenv, world))
        return results

    if isinstance(atom, (IndividualPropertyAtom, DatavaluedPropertyAtom)):
        prop = atom.property_predicate
        t_sub, t_obj = atom.arguments[0], atom.arguments[1]
        sub_bound, sub_val = _resolve_term(t_sub, env)
        obj_bound, obj_val = _resolve_term(t_obj, env)
        is_data = isinstance(atom, DatavaluedPropertyAtom)

        if sub_bound and obj_bound:
            vals = _get_prop_values(sub_val, prop)
            matched = any(_builtin_equal(v, obj_val) for v in vals) if is_data else (obj_val in vals)
            if matched:
                results.extend(_eval_body(rest, env, world))
            return results

        if sub_bound and not obj_bound:
            for v in _get_prop_values(sub_val, prop):
                nenv = dict(env)
                nenv[obj_val] = v
                results.extend(_eval_body(rest, nenv, world))
            return results

        if not sub_bound and obj_bound:
            for cand in list(world.individuals()):
                vals = _get_prop_values(cand, prop)
                matched = any(_builtin_equal(v, obj_val) for v in vals) if is_data else (obj_val in vals)
                if matched:
                    nenv = dict(env)
                    nenv[sub_val] = cand
                    results.extend(_eval_body(rest, nenv, world))
            return results

        doms = [d for d in prop.domain if isinstance(d, ThingClass)]
        cands = list({inst for d in doms for inst in d.instances(world=world)}) if doms else list(world.individuals())
        for cand in cands:
            for v in _get_prop_values(cand, prop):
                nenv = dict(env)
                nenv[sub_val] = cand
                if obj_val == sub_val:
                    if (not is_data and cand == v) or (is_data and _builtin_equal(cand, v)):
                        results.extend(_eval_body(rest, nenv, world))
                else:
                    nenv[obj_val] = v
                    results.extend(_eval_body(rest, nenv, world))
        return results

    if isinstance(atom, SameIndividualAtom):
        b0, v0 = _resolve_term(atom.arguments[0], env)
        b1, v1 = _resolve_term(atom.arguments[1], env)
        if b0 and b1 and v0 is v1:
            results.extend(_eval_body(rest, env, world))
        return results

    if isinstance(atom, DifferentIndividualsAtom):
        b0, v0 = _resolve_term(atom.arguments[0], env)
        b1, v1 = _resolve_term(atom.arguments[1], env)
        if b0 and b1 and v0 is not v1:
            results.extend(_eval_body(rest, env, world))
        return results

    if isinstance(atom, DataRangeAtom):
        b0, v0 = _resolve_term(atom.arguments[0], env)
        if b0:
            dr = atom.datarange
            ok = True
            if dr is int:
                ok = isinstance(v0, int) and not isinstance(v0, bool)
            elif dr is float:
                ok = isinstance(v0, (int, float)) and not isinstance(v0, bool)
            elif dr is str:
                ok = isinstance(v0, str)
            if ok:
                results.extend(_eval_body(rest, env, world))
        return results

    if isinstance(atom, BuiltinAtom):
        bname = str(atom.builtin).split("#")[-1]
        args = list(atom.arguments)
        if bname in _FUNCTION_BUILTINS and args:
            out_term = args[0]
            in_terms = args[1:]
            resolved_ins = []
            for t in in_terms:
                ok, v = _resolve_term(t, env)
                if not ok:
                    return []
                resolved_ins.append(v)
            out_bound, out_val = _resolve_term(out_term, env)
            try:
                ok, computed = _FUNCTION_BUILTINS[bname](out_val if out_bound else None, *resolved_ins)
            except (TypeError, ValueError, ZeroDivisionError):
                return []
            if not ok:
                return []
            nenv = dict(env)
            if not out_bound:
                nenv[out_val] = computed
            results.extend(_eval_body(rest, nenv, world))
            return results

        if bname in _PREDICATE_BUILTINS:
            resolved_args = []
            for t in args:
                ok, v = _resolve_term(t, env)
                if not ok:
                    return []
                resolved_args.append(v)
            try:
                if _PREDICATE_BUILTINS[bname](*resolved_args):
                    results.extend(_eval_body(rest, env, world))
            except (TypeError, ValueError):
                return []
            return results

    return results


def _apply_head(atoms: List[Any], env: Dict[str, Any]) -> Tuple[int, bool]:
    added = 0
    dl_trigger = False
    for atom in atoms:
        if isinstance(atom, ClassAtom):
            ok, subj = _resolve_term(atom.arguments[0], env)
            if ok and isinstance(subj, Thing):
                if _assert_class_membership(subj, atom.class_predicate):
                    added += 1
        elif isinstance(atom, IndividualPropertyAtom):
            ok0, subj = _resolve_term(atom.arguments[0], env)
            ok1, obj = _resolve_term(atom.arguments[1], env)
            if ok0 and ok1 and isinstance(subj, Thing) and isinstance(obj, Thing):
                if _set_prop_value(subj, atom.property_predicate, obj, is_data=False):
                    added += 1
                    if getattr(atom.property_predicate, "name", "") in _OWL_DL_TRIGGER_PROPS:
                        dl_trigger = True
        elif isinstance(atom, DatavaluedPropertyAtom):
            ok0, subj = _resolve_term(atom.arguments[0], env)
            ok1, val = _resolve_term(atom.arguments[1], env)
            if ok0 and ok1 and isinstance(subj, Thing):
                if _set_prop_value(subj, atom.property_predicate, val, is_data=True):
                    added += 1
                    if getattr(atom.property_predicate, "name", "") in _OWL_DL_TRIGGER_PROPS:
                        dl_trigger = True
    return added, dl_trigger


def execute_swrl_builtins(
    world: World,
    onto: Any,
    *,
    include_all_rules: bool = False,
    max_iterations: int = 12,
) -> SWRLRunStats:
    """Jalankan seluruh aturan SWRL pada `world` hingga fixpoint."""
    stats = SWRLRunStats()
    all_rules = list(world.rules())
    target_rules = all_rules if include_all_rules else [r for r in all_rules if _rule_has_builtin(r)]
    stats.rules_evaluated = len(all_rules)
    stats.builtin_rules_count = len(target_rules)
    if not target_rules:
        return stats

    with onto:
        for it in range(1, max_iterations + 1):
            stats.iterations = it
            iter_added = 0
            for rule in target_rules:
                body_atoms = list(rule.body)
                head_atoms = list(rule.head)
                bindings = _eval_body(body_atoms, {}, world)
                for env in bindings:
                    added, trig = _apply_head(head_atoms, env)
                    if trig:
                        stats.needs_dl_resync = True
                    if added:
                        iter_added += added
                        stats.firings += 1
                        lbl = rule.label[0] if getattr(rule, "label", None) else rule.name
                        if lbl not in stats.rule_trace:
                            stats.rule_trace.append(lbl)
            stats.triples_added += iter_added
            if iter_added == 0:
                break
    return stats


def _snapshot_atom(atom: Any) -> Tuple[str, Any, List[Any]]:
    if isinstance(atom, ClassAtom):
        return ("C", atom.class_predicate, list(atom.arguments))
    if isinstance(atom, IndividualPropertyAtom):
        return ("I", atom.property_predicate, list(atom.arguments))
    if isinstance(atom, DatavaluedPropertyAtom):
        return ("D", atom.property_predicate, list(atom.arguments))
    if isinstance(atom, BuiltinAtom):
        return ("B", atom.builtin, list(atom.arguments))
    if isinstance(atom, SameIndividualAtom):
        return ("S", None, list(atom.arguments))
    if isinstance(atom, DifferentIndividualsAtom):
        return ("F", None, list(atom.arguments))
    if isinstance(atom, DataRangeAtom):
        return ("R", atom.datarange, list(atom.arguments))
    raise TypeError(f"Tipe atom SWRL tidak dikenal: {type(atom)}")


def _rebuild_atom(imp: Imp, spec: Tuple[str, Any, List[Any]]) -> Any:
    kind, pred, args = spec
    new_args = [imp.get_variable(f"?{a.name}") if isinstance(a, Variable) else a for a in args]
    if kind == "C":
        atom = ClassAtom(class_predicate=pred)
    elif kind == "I":
        atom = IndividualPropertyAtom(property_predicate=pred)
    elif kind == "D":
        atom = DatavaluedPropertyAtom(property_predicate=pred)
    elif kind == "B":
        atom = BuiltinAtom()
        atom.builtin = pred
    elif kind == "S":
        atom = SameIndividualAtom()
    elif kind == "F":
        atom = DifferentIndividualsAtom()
    elif kind == "R":
        atom = DataRangeAtom(datarange=pred)
    else:
        raise TypeError(f"Kode atom SWRL tidak dikenal: {kind}")
    atom.arguments = new_args
    return atom


def _rule_hidden_from_hermit(imp: Imp) -> bool:
    """Sembunyikan aturan SWRL yang memiliki BuiltinAtom atau head DatavaluedPropertyAtom dari HermiT.

    HermiT gagal pada swrlb:* dan tidak mengembalikan inferensi DatavaluedProperty literal,
    serta normalisasi ratusan aturan literal memperlambat OWLNormalization secara signifikan.
    """
    if _rule_has_builtin(imp):
        return True
    for atom in list(imp.head):
        if isinstance(atom, DatavaluedPropertyAtom):
            return True
    return False


def _sync_hermit_without_builtins(world: World, onto: Any) -> Set[str]:
    """Jalankan HermiT pada World sambil menyembunyikan aturan SWRL built-in / DataProperty-head."""
    saved_rules: List[Tuple[Any, List[str], List[str], List[Tuple[str, Any, List[Any]]], List[Tuple[str, Any, List[Any]]]]] = []

    builtin_imps = [r for r in list(world.rules()) if _rule_hidden_from_hermit(r)]
    if builtin_imps:
        for r in builtin_imps:
            owner_onto = getattr(r.namespace, "ontology", onto) or onto
            body_snap = [_snapshot_atom(a) for a in list(r.body)]
            head_snap = [_snapshot_atom(a) for a in list(r.head)]
            saved_rules.append((
                owner_onto,
                list(getattr(r, "label", [])),
                list(getattr(r, "comment", [])),
                body_snap,
                head_snap,
            ))
            with owner_onto:
                destroy_entity(r)

    try:
        sync_reasoner_hermit(world, infer_property_values=True, debug=0)
    finally:
        if saved_rules:
            for owner_onto, labels, comments, body_snap, head_snap in saved_rules:
                with owner_onto:
                    imp = Imp()
                    imp.body = [_rebuild_atom(imp, s) for s in body_snap]
                    imp.head = [_rebuild_atom(imp, s) for s in head_snap]
                    if labels:
                        imp.label = labels
                    if comments:
                        imp.comment = comments
    return {lbl for _, labels, _, _, _ in saved_rules for lbl in labels}


def run_hybrid_reasoner(
    world: World,
    onto: Any,
    *,
    max_fixpoint_rounds: int = 3,
    force_resync: bool = False,
) -> SWRLRunStats:
    """Jalankan orkestrasi fixpoint: HermiT SROIQ(D) <-> W3C SWRL Built-in Reasoner."""
    total_stats = SWRLRunStats()

    _sync_hermit_without_builtins(world, onto)
    total_stats.hermit_passes += 1

    for _ in range(max_fixpoint_rounds):
        swrl_stats = execute_swrl_builtins(world, onto, include_all_rules=True)
        total_stats.rules_evaluated = swrl_stats.rules_evaluated
        total_stats.builtin_rules_count = swrl_stats.builtin_rules_count
        total_stats.firings += swrl_stats.firings
        total_stats.triples_added += swrl_stats.triples_added
        total_stats.iterations += swrl_stats.iterations
        total_stats.needs_dl_resync = total_stats.needs_dl_resync or swrl_stats.needs_dl_resync
        for lbl in swrl_stats.rule_trace:
            if lbl not in total_stats.rule_trace:
                total_stats.rule_trace.append(lbl)

        if swrl_stats.triples_added == 0:
            break
        if not force_resync and not swrl_stats.needs_dl_resync:
            break

        _sync_hermit_without_builtins(world, onto)
        total_stats.hermit_passes += 1

        follow_stats = execute_swrl_builtins(world, onto, include_all_rules=True, max_iterations=4)
        total_stats.firings += follow_stats.firings
        total_stats.triples_added += follow_stats.triples_added
        for lbl in follow_stats.rule_trace:
            if lbl not in total_stats.rule_trace:
                total_stats.rule_trace.append(lbl)
        if follow_stats.triples_added == 0 or (not force_resync and not follow_stats.needs_dl_resync):
            break

    return total_stats
