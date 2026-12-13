
"""HermiT analysis. Reference closure is used ONLY in independent tests."""
from pathlib import Path
import types
import csv
import hashlib

BASE = Path(__file__).resolve().parent


def load(name):
    with (BASE / name).open(encoding='utf-8') as f:
        return list(csv.DictReader(f))


def reference(edges):
    closure = set(edges)
    while True:
        new = closure | {
            (a, d)
            for a, b in closure
            for c, d in closure
            if b == c
        }
        if new == closure:
            return closure
        closure = new


def report(target, direct, closure, trace=None):
    impacted = {
        a for a, b in closure
        if b == target and a != target
    }

    direct_impacted = {
        a for a, b in direct
        if b == target and a != target
    }

    tests = [
        r for r in (
            load('traceability.csv')
            if trace is None else trace
        )
        if r['component'] in impacted | {target}
    ]

    return {
        'target': target,
        'direct': sorted(direct_impacted),
        'indirect': sorted(impacted - direct_impacted),
        'tests': tests,
        'edges': sorted(direct)
    }


def actual_owl(
    path=BASE / 'ImpactGraph.owl',
    remove_demo_edge=False
):
    from owlready2 import World, sync_reasoner

    path = Path(path).resolve()
    world = World()

    try:
        with path.open("rb") as f:
            onto = world.get_ontology(
                path.as_uri()
            ).load(fileobj=f)

        ns = world.get_namespace(
            'http://impactgraph.ai/ontology#'
        )

        if remove_demo_edge:
            ns.Diagnosis.directlyDependsOn.remove(
                ns.DiagnosticRule
            )

        # Ask HermiT for class membership.
        # Temporary query classes exist only in memory.

        targets = list(
            ns.SoftwareComponent.instances()
        )

        query_classes = {}

        with onto:
            for i, target in enumerate(targets):
                q = types.new_class(
                    'ImpactGraphQueryTemporary' + str(i),
                    (ns.SoftwareComponent,)
                )

                q.equivalent_to.append(
                    ns.SoftwareComponent
                    & ns.dependsOn.value(target)
                )

                query_classes[target.name] = q

            sync_reasoner(world, debug=0)

        direct = {
            (a.name, b.name)
            for a, b in
            ns.directlyDependsOn.get_relations()
        }

        closure = {
            (a.name, target)
            for target, q in query_classes.items()
            for a in q.instances()
        }

        if not direct <= closure:
            raise RuntimeError(
                'HermiT query results did not include '
                'all direct dependencies. '
                'No simulated results will be shown.'
            )

        components = sorted(
            i.name for i in
            ns.SoftwareComponent.instances()
        )

        implementations = {
            (a.name, b.name)
            for a, b in ns.implements.get_relations()
        }

        verification = {
            (a.name, b.name)
            for a, b in ns.verifies.get_relations()
        }

        trace = [
            {
                'component': c,
                'requirement': r,
                'test': t
            }
            for c, r in sorted(implementations)
            for t, q in sorted(verification)
            if q == r
        ]

        return {
            'direct': direct,
            'closure': closure,
            'components': components,
            'trace': trace,
            'classified': sorted(
                i.name for i in
                ns.DependentComponent.instances()
            ),
            'sha256': hashlib.sha256(
                path.read_bytes()
            ).hexdigest()
        }

    finally:
        world.close()
