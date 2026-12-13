
import csv
import io
import re
import xml.etree.ElementTree as ET
from reason import BASE

IG = 'http://impactgraph.ai/ontology#'
RDF = 'http://www.w3.org/1999/02/22-rdf-syntax-ns#'
OWL = 'http://www.w3.org/2002/07/owl#'


def create_project(text, destination):

    reader = csv.DictReader(
        io.StringIO(text.lstrip('\ufeff'))
    )

    if reader.fieldnames != [
        'component',
        'depends_on',
        'requirement',
        'test'
    ]:

        raise ValueError(
            'CSV header must be component,depends_on,requirement,test'
        )

    rows = list(reader)

    if not rows or len(rows) > 500:

        raise ValueError('Provide 1 to 500 rows.')

    types = {}
    edges, links = set(), set()

    def register(name, kind):

        if not re.fullmatch(
            r'[A-Za-z][A-Za-z0-9_]{0,79}',
            name
        ):

            raise ValueError(
                'Use identifiers like LoginService or FR01: '
                + name
            )

        if (
            name.startswith('ImpactGraphQueryTemporary')
            or name == 'CustomProject'
        ):

            raise ValueError(
                'Reserved identifier: ' + name
            )

        if name in types and types[name] != kind:

            raise ValueError(
                'Identifier used for two different types: '
                + name
            )

        types[name] = kind

    for row in rows:

        if None in row or any(
            v is None for v in row.values()
        ):

            raise ValueError(
                'Each row must have four columns.'
            )

        c, d, r, t = [
            row[k].strip()
            for k in reader.fieldnames
        ]

        register(c, 'SoftwareComponent')

        if d:

            register(d, 'SoftwareComponent')
            edges.add((c, d))

        if bool(r) != bool(t):

            raise ValueError(
                'Requirement and test must both be provided or both blank.'
            )

        if r:

            register(
                r,
                'NonFunctionalRequirement'
                if r.startswith('NFR')
                else 'FunctionalRequirement'
            )

            register(t, 'TestCase')

            links.add((c, r, t))

    if sum(
        k == 'SoftwareComponent'
        for k in types.values()
    ) > 100:

        raise ValueError('Maximum 100 components.')

    tree = ET.parse(BASE / 'ImpactGraph.owl')

    root = tree.getroot()

    for node in list(root):

        if any(
            x.get('{' + RDF + '}resource')
            == OWL + 'NamedIndividual'
            for x in node.findall('{' + RDF + '}type')
        ):

            root.remove(node)

    reserved = {
        node.get('{' + RDF + '}about', '').removeprefix(IG)
        for node in root
    }

    if reserved.intersection(types):

        raise ValueError(
            'Identifier conflicts with ontology vocabulary.'
        )

    def individual(name, kind):

        node = ET.SubElement(
            root,
            '{' + RDF + '}Description',
            {'{' + RDF + '}about': IG + name}
        )

        for cls in [
            OWL + 'NamedIndividual',
            IG + kind
        ]:

            ET.SubElement(
                node,
                '{' + RDF + '}type',
                {'{' + RDF + '}resource': cls}
            )

        return node

    def link(node, prop, target):

        ET.SubElement(
            node,
            '{' + IG + '}' + prop,
            {'{' + RDF + '}resource': IG + target}
        )

    nodes = {
        n: individual(n, k)
        for n, k in sorted(types.items())
    }

    project = individual(
        'CustomProject',
        'SoftwareProject'
    )

    for n, k in types.items():

        if k == 'SoftwareComponent':

            link(project, 'hasComponent', n)

    for a, b in sorted(edges):

        link(
            nodes[a],
            'directlyDependsOn',
            b
        )

    for c, r, t in sorted(links):

        link(nodes[c], 'implements', r)
        link(nodes[t], 'verifies', r)

    tree.write(
        destination,
        encoding='utf-8',
        xml_declaration=True
    )
