# ImpactGraph AI — CF321
Radwa Ahmed Mohamed Mohamed (24030081) · Rana Maged Abdellatif (24030074)
Innovation University | Fundamentals of AI

## Purpose
Independent software change impact and regression test recommendation prototype. AutoGuard is a design-only case study from the updated 30-page SRS (pp. 15, 19, 21–25, 27–28). No connection to its code or database. All 25 in-scope requirements and planned test identifiers are modeled; Future Work is excluded. The 29 component names include logical feature areas from the RTM, not only physical code modules. Dependencies are conservative design interpretations recorded in dependencies.csv, not extracted from running code. Results indicate potential impact, not confirmed defects or guaranteed complete coverage.

## Required demo in Protégé
1. Clone or download this repository into its own folder. Open ImpactGraph.owl from this folder in Protégé; do not open an older copy.
2. Entities > Classes: inspect SoftwareComponent, Requirement and its subclasses, TestCase, SoftwareProject, SoftwareChange and DependentComponent. DependentComponent is defined as SoftwareComponent and (dependsOn some SoftwareComponent), an equivalent class with an existential restriction (Lab 12). Its membership is inferred, not asserted.
3. Entities > Object properties: directlyDependsOn is a subproperty of dependsOn; dependsOn is transitive. isImplementedBy is the inverse of implements. Data properties record source notes and planned status.
4. Reasoner > HermiT > Start reasoner. Check consistency. Open DL Query, select Individuals, run each query in queries.txt. Prefix ig: is the namespace shown in Protégé. Q1 finds known dependents of DiagnosticRule; Q2 direct dependents; Q3 recommends tests for the changed or dependent components; Q4 shows inferred class membership. A missing inference is not proof of no impact.
5. Before/after demo: back up the OWL file. In Individuals select Diagnosis, remove ONLY the directlyDependsOn assertion pointing to DiagnosticRule, synchronize/restart HermiT, rerun Q1/Q3. The WebInterface dependency on DiagnosticRule should no longer be inferred. Restore the assertion after the demo. Do not delete the individual. Save Ctrl+S when demonstrating the application.
6. Optional Lab 14 practice: queries.sparql contains three separate SELECT queries. Run them separately in a SPARQL environment. The third uses property paths over asserted facts, not a substitute for HermiT.

## Optional integrated application / creativity bonus
Install Python 3 and Java (JDK/JRE accessible from the command line; the Java bundled inside Protégé may not be on PATH). In the extracted project folder run:

    python -m pip install -r requirements.txt
    python app.py

On Windows you may instead double-click Start-Windows.bat. Keep the terminal open. Browse to http://127.0.0.1:8000. Select DiagnosticRule. The Python backend calls HermiT through Owlready2 and obtains inferred dependency results; direct dependencies and requirement/test traceability are read from the same ontology. The dashboard distinguishes direct and indirect-only impact, displays a graph and recommends tests. The recommendation is a traceability join over reasoner-derived impact, not actual test execution. No reference-closure fallback is used. Save the edited OWL in Protégé to the same path, then click Re-analyze saved ontology; the server detects the changed file and reruns HermiT. Restore the assertion, save, and re-analyze again. The displayed snapshot hash identifies the analyzed file. If startup fails, inspect the terminal and verify Java/Python/dependencies. The automated reasoning tests passed; full application integration is a separate check.

## Custom project workspace
Download `custom_example.csv` from the dashboard or repository. The required header is `component,depends_on,requirement,test`. Upload structured component dependencies and requirement/test links, not raw source code or PDF files. The application generates `CustomProject.owl` separately using the same ontology vocabulary and runs HermiT on it. The original `ImpactGraph.owl` is unchanged. A custom project must be uploaded again after restarting the server. `CustomProject.owl` is included as a sample generated ontology.

## Verification and limitations
Run `python test_reference.py` to reproduce the six independently computed reference checks. They passed during preparation. test_results.csv distinguishes those checks from actual HermiT measurements. Run `python test_hermit.py` locally to create hermit_test_results.csv with seven actual HermiT checks, including an in-memory fact deletion and inferred class membership. It does not change the OWL file on disk. HermiT was unavailable in the initial preparation environment, but was subsequently tested on the student's Windows machine. Initial syntax and RDF/XML checks were supplemented by the local HermiT run. Local execution on December 13, 2026 passed all seven HermiT checks; measured results are included in `hermit_test_results.csv`. The separate AutoGuard tests are planned, not executed by this system.

## Repository contents
ImpactGraph.owl, dependencies.csv, traceability.csv, queries.txt, queries.sparql, test_reference.py, test_hermit.py, test_results.csv, app.py, reason.py, index.html, requirements.txt, Start-Windows.bat, custom_project.py, custom_example.csv, CustomProject.owl, README.md. The measured `hermit_test_results.csv` is included. Do not include AutoGuard source or database files.

## Discussion
Explain the problem, model classes and facts, the transitive axiom and inferred WebInterface dependency, then change a fact and demonstrate updated reasoning. Show application output after the same edit. No machine learning or automatic source analysis is claimed; this is symbolic AI.
