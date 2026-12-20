#!/usr/bin/env python3
"""Build the static, searchable file catalog used by docs/map/index.html."""

from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "docs" / "map" / "catalog.js"

MODULES = {
    "R0010": ("System access and transactions", "Operator sign-in, menus, screen flow, and transaction routing."),
    "R0011": ("Person records", "Person registration and maintenance, including income, family links, and historical details."),
    "R0012": ("Batch processing", "Scheduled or bulk work, batch controls, and related reporting."),
    "R0013": ("Core calculations", "Shared pension-calculation routines and calculation checks."),
    "R0014": ("Disability benefits", "Disability assessment, eligibility, benefit calculations, and related casework."),
    "R0015": ("Old-age benefits", "Old-age pension applications, calculations, and payment-related workflows."),
    "R0016": ("Survivor benefits", "Benefits for surviving spouses and children."),
    "R0017": ("Work-injury benefits", "Work-related injury cases and associated benefit processing."),
    "R0018": ("Special processing", "Exceptional cases and specialized processing routines."),
    "R0019": ("Enquiries and reports", "Person lookups, transaction and payment enquiries, and reporting."),
    "R001A": ("Administration", "Administrative functions within the shared R001 system."),
    "R001B": ("Batch utilities", "Shared utilities used by batch processing."),
    "R001C": ("System control", "Control and coordination routines used by the wider system."),
    "R001H": ("Help", "Help-related routines."),
    "R001I": ("Income processing", "Income data processing and related workflows."),
    "R001N": ("New registrations", "Shared routines for registering new information."),
    "R001O": ("Operational support", "A supporting routine in the R001 system."),
    "R001S": ("System utilities", "General system support routines."),
    "R001T": ("Transaction support", "Shared transaction-processing routines."),
    "R001U": ("Update operations", "Shared routines that update existing records."),
    "R001X": ("Exit and termination", "Routines for leaving or terminating a system flow."),
}

SUBAREAS = {
    "R0010": {
        "01": ("Sign-in screen", "requests the operator's user ID."),
        "02": ("User validation", "checks the user before the system continues."),
        "03": ("Main menu", "handles the selection of a system function."),
        "04": ("Forms and transactions", "starts or routes form and transaction work."),
    },
    "R0011": {
        "00": ("Person data", "enters or checks core person information."),
        "10": ("Income registration", "handles income information."),
        "20": ("Family relationships", "handles family links."),
        "30": ("Citizenship and residency", "handles nationality or residence details."),
        "40": ("Person attributes", "handles other person details."),
        "50": ("Status changes", "handles changes to a person's status."),
        "60": ("Historical information", "handles historical records."),
        "70": ("Special cases", "supports exceptional registration cases."),
        "80": ("Validation", "checks complex person-record details."),
        "90": ("Completion", "supports final processing and confirmation."),
    },
    "R0012": {
        "00": ("Batch setup", "sets up or starts batch work."),
        "01": ("Batch control", "coordinates batch execution."),
        "10": ("Batch reporting", "supports batch reports."),
        "20": ("Batch validation", "checks batch data."),
        "30": ("Batch completion", "supports the completion of batch work."),
    },
    "R0013": {
        "00": ("Calculation engine", "starts the shared pension-calculation work."),
        "10": ("Pension formulas", "applies pension formulas."),
        "11": ("Supplementary calculations", "performs additional calculation work."),
        "30": ("Special rules", "applies special pension rules."),
        "50": ("Calculation validation", "checks calculation results."),
        "52": ("Recalculation", "supports recalculation."),
        "60": ("Historical adjustments", "supports historical calculation adjustments."),
    },
    "R0014": {
        "00": ("Application intake", "starts disability-benefit casework."),
        "10": ("Assessment", "supports disability assessment and grading."),
        "12": ("Disability degree", "calculates or handles the degree of disability."),
        "15": ("Medical evaluations", "supports medical evaluations."),
        "20": ("Work capacity", "supports work-capacity assessment."),
        "30": ("Income evaluation", "handles income information for disability cases."),
        "40": ("Benefit calculation", "supports disability-benefit calculations."),
        "50": ("Payment processing", "supports payment-related work."),
        "60": ("Appeals and reconsiderations", "supports review of disability cases."),
        "80": ("Special cases", "handles exceptional disability-benefit cases."),
    },
    "R0015": {
        "10": ("Application start", "starts old-age pension processing."),
        "20": ("Pension calculation", "supports standard old-age pension calculations."),
        "30": ("Enhanced rules", "supports additional old-age pension rules."),
        "40": ("Special pension types", "supports special schemes such as early retirement."),
        "50": ("Payment processing", "supports old-age pension payments."),
        "60": ("Final checks", "supports final validation of old-age pension work."),
    },
    "R0016": {
        "00": ("Survivor-benefit intake", "starts survivor-benefit processing."),
        "02": ("Spouse benefits", "supports widow or widower pension processing."),
        "03": ("Calculation variants", "supports survivor-benefit calculation variants."),
        "05": ("Orphan benefits", "supports benefits for children who have lost a parent."),
        "10": ("Survivor-benefit types", "supports other survivor-benefit workflows."),
    },
    "R0017": {
        "00": ("Work-injury intake", "starts occupational-injury registration."),
        "02": ("Injury assessment", "supports work-injury assessment and classification."),
        "03": ("Injury degree", "handles the degree of work-related injury."),
        "09": ("Special cases", "supports exceptional work-injury cases."),
        "10": ("Final processing", "supports the final processing of work-injury cases."),
    },
    "R0019": {
        "99": ("Enquiries and reports", "retrieves information or supports reporting."),
    },
}

KNOWN_FILES = {
    "A0010301": "The module guide calls this an administrative program and possible variant of R0010301. Its source header says it blocks form registration in production; the exact relationship is unclear.",
    "G0019999": "The source header says this routine checks the social-security office number and functions available to a user.",
    "J0010301": "The module guide identifies this as a job-control and scheduling program.",
    "R0010101": "The existing system guide identifies this as the initial screen that asks the operator for a user ID.",
    "R0010201": "The existing system guide identifies this as the user-validation step before the main menu.",
    "R0010301": "The source header and system guide identify this as the main function-selection menu.",
    "R0010401": "The system guide places this program at the start of new-form registration.",
    "R0010410": "The system guide identifies this large routine as the transaction builder and manager.",
    "R0011001": "The system guide places this program in the person-data entry and validation workflow.",
    "R0011101": "The system guide places this program in the income-registration workflow.",
    "R0011201": "The system guide places this program in family-relationship processing.",
    "R0013001": "The system guide identifies this as the main pension-calculation engine.",
    "R0014121": "The system guide places this program in disability-degree calculation and assessment.",
    "R0015201": "The system guide places this program in standard old-age pension calculations.",
    "R0016001": "The system guide identifies this as the start of survivor-benefit processing.",
    "R0017001": "The system guide identifies this as the start of occupational-injury registration.",
}

COBOL_DESCRIPTIONS = {
    "FO04D1X1": "Selects pension-register records for a report about people who do not have standard benefits.",
    "FO04F1X1": "A COBOL form-processing utility in the historical GML directory; the module guide groups it with form handling.",
    "FRMERK": "A COBOL utility for marking forms, as identified by its program name and the module guide.",
    "FRREDIG": "A COBOL utility for editing forms, as identified by its program name and the module guide.",
    "PLUKKFR": "Selects or picks form-related records for processing, as identified by the module guide.",
    "PLUKKFRN": "A form-selection COBOL variant retained alongside PLUKKFR in the historical GML directory.",
    "R001BYDL": "Finds the correct social-security office number for Oslo and a department number for Bergen, translating municipality-number input into the office grouping needed by the report.",
}

DOC_DESCRIPTIONS = {
    "README.md": "Introduces DSF, its history, technology, and the documentation available in this repository.",
    "LICENSE.md": "States the license terms that apply to this repository.",
    "docs/ARCHITECTURE.md": "Explains the system's main technologies, operating model, and shared data areas.",
    "docs/DEVELOPER_GUIDE.md": "Onboards readers to the PL/I code, naming conventions, and common investigation tasks.",
    "docs/DIAGRAMS.md": "Collects architecture, transaction-flow, module, and data-flow diagrams.",
    "docs/GLOSSARY.md": "Translates Norwegian pension, welfare, and mainframe terms used in the code.",
    "docs/MODULE_STRUCTURE.md": "Explains the program naming scheme, functional modules, and known relationships.",
    "docs/README.md": "Provides a guide to the existing documentation and its intended audiences.",
    "docs/REFACTORING_GUIDE.md": "Discusses a phased approach to studying and modernizing the historic system.",
    "src/database.txt": "Describes the shared person-record layout and many of the fields used by the programs.",
    "tools/build_map.py": "Regenerates the map's file catalog from the repository contents.",
    "docs/map/index.html": "Implements the interactive, dependency-free architecture map and guided tours.",
    "docs/map/catalog.js": "Contains the generated file-by-file catalog loaded by the interactive map.",
}

MODULE_DESCRIPTIONS = {
    "R001": ("Shared R001 system support", "A shared infrastructure routine supporting multiple system workflows."),
    "P001": ("Shared data definitions", "A shared PL/I declaration or include-related file used to describe common data areas."),
    "S001": ("Screen and map support", "A screen/map-related file used by the CICS interaction layer."),
    "A001": ("Administrative tools", "An administrative routine that supports operator-facing system controls."),
    "G001": ("General utilities", "A general-purpose utility shared by the system."),
    "J001": ("Job control", "A routine associated with mainframe job control or scheduling."),
}

LAYER_DETAILS = {
    "interaction": ("Operator interaction", "The CICS-facing entry points: sign-in, menus, forms, and transaction routing."),
    "business": ("Casework and benefits", "The registration, calculation, payment, enquiry, and batch workflows that implement system functions."),
    "shared": ("Shared data and utilities", "Common data layouts, database notes, and supporting routines used across workflows."),
    "documentation": ("Guides and map", "Human-written guidance and the files that build or render this interactive map."),
}


def module_for(path: str) -> str:
    stem = Path(path).stem.upper()
    for prefix in sorted((*MODULES, *MODULE_DESCRIPTIONS), key=len, reverse=True):
        if stem.startswith(prefix):
            return prefix
    return "Other repository files"


def layer_for(path: str, module: str) -> str:
    if path.startswith(("docs/", "tools/")) or path in {"README.md", "LICENSE.md"}:
        return "documentation"
    if module in {"R0010", "R001A", "R001H", "R001S", "R001T", "R001X", "S001", "A001"}:
        return "interaction"
    if module in {
        "R0011", "R0012", "R0013", "R0014", "R0015", "R0016", "R0017", "R0018",
        "R0019", "R001I", "R001N", "R001U",
    }:
        return "business"
    return "shared"


def language_for(path: str) -> str:
    suffix = Path(path).suffix.lower()
    return {
        ".pli": "PL/I",
        ".cobol": "COBOL",
        ".md": "Markdown",
        ".txt": "Text data/layout",
        ".html": "HTML, CSS, and JavaScript",
        ".js": "JavaScript data",
        ".py": "Python",
    }.get(suffix, "Other")


def explanation_for(path: str, module: str, layer: str) -> tuple[str, str]:
    if path in DOC_DESCRIPTIONS:
        return DOC_DESCRIPTIONS[path], "Repository file"

    stem = Path(path).stem.upper()
    if stem in KNOWN_FILES:
        description = KNOWN_FILES[stem]
        if path.startswith("src/GML/"):
            description += " This copy is kept in the historical GML directory."
        return description, "Named in the existing system guide"

    if path.startswith("src/GML/") and Path(path).suffix.lower() == ".cobol":
        if stem in COBOL_DESCRIPTIONS:
            return COBOL_DESCRIPTIONS[stem], "Source header or module guide"
        return (
            "A COBOL utility preserved in the historical GML directory. Its source comments and program ID are the best clues to its specific job.",
            "Historical folder and source language",
        )

    if module in MODULES:
        title, purpose = MODULES[module]
        code = stem[len(module):len(module) + 2]
        subarea = SUBAREAS.get(module, {}).get(code)
        if subarea:
            subarea_name, subarea_purpose = subarea
            summary = (
                f"A {language_for(path)} file in {title}. The {subarea_name.lower()} group {subarea_purpose} "
                f"This is a module-level orientation; the file's own comments are needed to confirm its exact transaction."
            )
            basis = "Module guide and filename family"
        else:
            summary = (
                f"A {language_for(path)} file in {title}. This area {purpose.lower()} "
                "The exact behavior of this individual routine is not described in the repository guide."
            )
            basis = "Module guide and filename family"
        if path.startswith("src/GML/"):
            summary += " Its location marks it as a GML-directory copy or historical variant."
        return summary, basis

    if module in MODULE_DESCRIPTIONS:
        title, purpose = MODULE_DESCRIPTIONS[module]
        summary = f"{language_for(path)} file: {purpose} The exact behavior is not individually described in the repository guide."
        if path.startswith("src/GML/"):
            summary += " Its location marks it as a GML-directory copy or historical variant."
        return summary, title

    if path.startswith("src/GML/"):
        return (
            "A source file preserved in the historical GML directory. The filename, source language, and original comments are the available clues to its role.",
            "Historical folder and source language",
        )

    return (
        f"A {language_for(path)} file in the repository. Its filename and source comments are the available clues to its specific role.",
        LAYER_DETAILS[layer][0],
    )


def build_catalog() -> list[dict[str, str]]:
    tracked_and_new = subprocess.check_output(
        ["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"],
        cwd=ROOT,
    ).decode("utf-8").split("\0")
    files = sorted(
        (
            path
            for path in tracked_and_new
            if path
            and path != OUTPUT.relative_to(ROOT).as_posix()
            and (ROOT / path).is_file()
        ),
        key=str.casefold,
    )
    files.append(OUTPUT.relative_to(ROOT).as_posix())
    catalog = []
    for path in sorted(files, key=str.casefold):
        module = module_for(path)
        layer = layer_for(path, module)
        description, basis = explanation_for(path, module, layer)
        catalog.append({
            "path": path,
            "name": Path(path).name,
            "moduleCode": module,
            "module": MODULES.get(module, MODULE_DESCRIPTIONS.get(module, (module, "")))[0],
            "layer": layer,
            "language": language_for(path),
            "description": description,
            "basis": basis,
        })
    return catalog


def render(catalog: list[dict[str, str]]) -> str:
    records = []
    for file in catalog:
        record = json.dumps(file, ensure_ascii=True, separators=(",", ":"))
        record = record.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
        records.append(f"  {record}")
    return "window.DSF_FILES = [\n" + ",\n".join(records) + "\n];\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="fail if the generated catalog is out of date")
    args = parser.parse_args()
    content = render(build_catalog())
    if args.check:
        if not OUTPUT.exists() or OUTPUT.read_text(encoding="utf-8") != content:
            print("File catalog is out of date. Run: python3 tools/build_map.py")
            return 1
        print(f"Catalog is current ({len(build_catalog())} files).")
        return 0
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(content, encoding="utf-8")
    print(f"Wrote {OUTPUT.relative_to(ROOT)} ({len(build_catalog())} files).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
