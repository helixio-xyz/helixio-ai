"""Run the skill examples and check names, product builders and risk presets against the package."""

import collections
import datetime as dt
import os
import re
import runpy
import tomllib
from pathlib import Path

import helixio as hlx
import pytest

from helixio_ai import skill_manager as manager

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/helixio"
EXAMPLES = Path(os.environ.get("HELIXIO_EXAMPLES", ROOT.parent / "helixio/examples/python"))
requires_checkout = pytest.mark.skipif(not EXAMPLES.is_dir(), reason="requires pinned examples")


FLOOR = 1_000
DOCUMENTS = {
    p.relative_to(SKILL).as_posix(): p.read_text(encoding="utf-8") for p in SKILL.rglob("*.md")
}
assert all(len(text) >= FLOOR for text in DOCUMENTS.values())
FENCE = re.compile(r"```python\n(.*?)```", re.DOTALL)
HLX_NAME = re.compile(r"\bhlx\.([A-Za-z_]\w*)(?:\.([A-Za-z_]\w*))?")
CODE_SPAN = re.compile(r"`([A-Za-z_][A-Za-z_0-9]*)`")
EXAMPLE = re.compile(r"`(?:examples/python/)?([a-z]+/[a-z_0-9]+)(?:\.py)?`")


def test_the_skill_has_its_entry_and_its_references():
    assert "SKILL.md" in DOCUMENTS, f"the skill has no SKILL.md; it holds {sorted(DOCUMENTS)}"
    linked = set(re.findall(r"\]\((references/[a-z_0-9/-]+\.md)\)", DOCUMENTS["SKILL.md"]))
    held = {name for name in DOCUMENTS if name != "SKILL.md"}
    assert linked == held, (
        f"SKILL.md links {sorted(linked)} and the folder holds {sorted(held)}; a "
        "reference the entry does not link is never loaded"
    )


def test_the_entry_states_its_name_and_when_to_use_it():
    front = re.match(r"---\n(.*?)\n---\n", DOCUMENTS["SKILL.md"], re.DOTALL)
    assert front, "SKILL.md no longer opens with its frontmatter"
    fields = dict(line.split(": ", 1) for line in front.group(1).splitlines())
    assert fields.get("name") == "helixio"
    assert "Use when" in fields.get("description", ""), (
        "the description says when the skill applies"
    )


@pytest.mark.parametrize("name", sorted(DOCUMENTS))
def test_every_name_a_skill_document_spells_is_exported(name):
    missing = []
    for top, member in sorted(set(HLX_NAME.findall(DOCUMENTS[name]))):
        if top not in hlx.__all__:
            missing.append(f"hlx.{top}")
        elif member and not member.startswith("_") and not hasattr(getattr(hlx, top), member):
            # `<name>` and `<Name>` placeholders are not word characters, so a
            # spelled member is a real one.
            missing.append(f"hlx.{top}.{member}")
    assert not missing, f"{name} spells names helixio does not have: {missing}"


@pytest.mark.parametrize("name", sorted(DOCUMENTS))
def test_every_block_of_a_skill_document_runs(name):
    """A document's blocks run in order in one namespace, as a reader who
    follows it top to bottom runs them."""
    blocks = FENCE.findall(DOCUMENTS[name])
    assert blocks, f"{name} carries no python block; a skill document shows what it says"
    namespace: dict = {"__name__": "__skill__"}
    for position, block in enumerate(blocks, 1):
        exec(compile(block, f"{name}#{position}", "exec"), namespace)  # noqa: S102


def test_api_index_matches_package_exports():
    package = DOCUMENTS["references/api.md"].split("## Package", 1)[1].split("###", 1)[0]
    assert set(CODE_SPAN.findall(package)) == set(hlx.__all__)


def test_the_products_reference_names_every_builder():
    named = set(CODE_SPAN.findall(DOCUMENTS["references/products.md"]))
    builders = {
        n for n in dir(hlx.products) if n[0].islower() and callable(getattr(hlx.products, n))
    }
    assert len(builders) > 40, (
        f"only {len(builders)} builders found; the read is not reaching the module"
    )
    assert not builders - named, (
        f"builders the products reference does not name: {sorted(builders - named)}"
    )


def test_the_risk_reference_names_the_presets_the_catalogue_holds():
    text = DOCUMENTS["references/risk.md"]
    table = text[text.index("| Class | Presets |") : text.index("What the names mean")]
    named = set(re.findall(r"`(?:hlx\.risk\.)?([A-Z][A-Z0-9_]+)`", table))
    held = set(hlx.risk.catalogue().to_dict()["name"])
    assert len(held) > 20, f"the catalogue holds only {len(held)} presets"
    assert named == held, (
        f"missing from the reference: {sorted(held - named)}; "
        f"named and not in the catalogue: {sorted(named - held)}"
    )


@requires_checkout
def test_every_example_the_skill_points_to_exists():
    known = {
        p.relative_to(EXAMPLES).with_suffix("").as_posix()
        for p in EXAMPLES.glob("*/*.py")
        if p.name != "__init__.py"
    }
    pointed = {
        stem
        for text in DOCUMENTS.values()
        for stem in EXAMPLE.findall(text)
        if stem.split("/")[0] in {name.split("/")[0] for name in known}
    }
    assert len(pointed) > 30, f"only {len(pointed)} example pointers found"
    assert not pointed - known, (
        f"the skill points to examples that do not exist: {sorted(pointed - known)}"
    )


#: The desk requests the reference answers as worked examples, each a heading the
#: reference carries and a block the gate above runs.
CANONICAL_REQUESTS = (
    "Price 10k usd sofr 5y5y, calculate roll and carry for the next 3mths",
    "price 5y vs 10y zaronia",
    "Create 10k SAGB 10Y vs 10y swap attached to a portfolio, calculate carry for the next 3 mth",
)


def test_the_entry_names_the_desk_verbs_the_package_holds():
    entry = DOCUMENTS["SKILL.md"]
    for verb in ("carry_roll", "carry_roll_by_trade"):
        assert hasattr(hlx.Book, verb), f"hlx.Book has no {verb}; the skill teaches it"
        assert f"book.{verb}(" in entry, f"the entry does not show book.{verb}(...)"
    assert "dv01=" in entry, "the entry does not show sizing a position with dv01="
    assert "dv01" in hlx.Book.add.__doc__, "Book.add no longer documents dv01="


@pytest.mark.parametrize("request_text", CANONICAL_REQUESTS)
def test_the_reference_works_each_canonical_request(request_text):
    assert f'Worked example: "{request_text}"' in DOCUMENTS["references/worked_examples.md"], (
        f"the reference carries no worked example for {request_text!r}"
    )


def test_every_call_the_glossary_maps_to_is_exported():
    glossary = DOCUMENTS["references/desk_glossary.md"]
    calls = set(re.findall(r"`hlx\.((?:[a-z_]+\.)*[A-Za-z_]+)\(", glossary))
    assert len(calls) > 3, f"only {len(calls)} hlx calls found in the glossary"
    missing = []
    for dotted in sorted(calls):
        target = hlx
        for part in dotted.split("."):
            target = getattr(target, part, None)
            if target is None:
                missing.append(f"hlx.{dotted}")
                break
    assert not missing, f"the glossary maps to calls helixio does not have: {missing}"
    methods = set(re.findall(r"`(?:book|market|instrument)\.([a-z_]+)\(", glossary))
    owners = (hlx.Book, hlx.MarketContext, hlx.Instrument)
    absent = sorted(m for m in methods if not any(hasattr(o, m) for o in owners))
    assert not absent, f"the glossary names methods no book, market or instrument has: {absent}"


def test_setup_routes():
    guide = DOCUMENTS["references/installation.md"]
    version = hlx.__version__
    project = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]
    for term in (
        "Windows x86-64",
        "macOS",
        "Linux",
        "Rust 1.100",
        "[pandas]",
        "[polars]",
        project["requires-python"].removeprefix(">="),
        "./crates/helixio",
    ):
        assert term in guide
    assert f"helixio=={version}" in DOCUMENTS["SKILL.md"]


@requires_checkout
def test_every_builder_has_an_example_route():
    known = {
        p.relative_to(EXAMPLES).with_suffix("").as_posix()
        for p in EXAMPLES.glob("*/*.py")
        if p.name != "__init__.py"
    }
    covered = set()
    for line in DOCUMENTS["references/products.md"].splitlines():
        if line.startswith("| ") and set(EXAMPLE.findall(line)) & known:
            covered.update(CODE_SPAN.findall(line.split("|")[1]))
    expected = {
        n for n in dir(hlx.products) if n[0].islower() and callable(getattr(hlx.products, n))
    }
    assert expected == covered


def test_ambiguous_inputs():
    entry = DOCUMENTS["SKILL.md"]
    for term in (
        "50 million",
        "50 billion",
        "notional, face or DV01",
        "Confirm payer or receiver",
        "per leg or in total",
        "negative DV01",
    ):
        assert term in entry
    assert "confirm the side" in DOCUMENTS["references/desk_glossary.md"]


# --- Product cards ---------------------------------------------------------------

#: The parts of a card, in the order every card carries them.
CARD_PARTS = (
    "Build.",
    "Market needs.",
    "Market template.",
    "Recipe.",
    "Measures.",
    "FpML.",
    "Example.",
    "Notes.",
)
CARD = re.compile(r"^### (\w+)\n(.*?)(?=^### |^## |\Z)", re.DOTALL | re.MULTILINE)
FAMILY_PAGES = sorted(name for name in DOCUMENTS if name.startswith("references/products/"))
TEMPLATE_LINE = re.compile(r"\*\*Market template\.\*\* `([^`]+)`")


def registered_products():
    names = [str(kind) for kind in hlx.products.ProductKind.members()]
    assert len(names) > 50
    return names


def product_cards():
    """Every card as (page, product, body): a one-word third-level heading
    whose body carries a generated region."""
    return [
        (page, product, body)
        for page in FAMILY_PAGES
        for product, body in CARD.findall(DOCUMENTS[page])
        if "<!-- generated:start" in body
    ]


def test_the_seam_collects_the_product_family_pages():
    assert len(FAMILY_PAGES) >= 7, f"only {FAMILY_PAGES} collected under references/products"


CARDS = product_cards()
CARD_IDS = [product for _, product, _ in CARDS]


@pytest.fixture(scope="module")
def market_templates():
    """The names the market templates page defines, by running it once."""
    namespace: dict = {"__name__": "__skill__"}
    for block in FENCE.findall(DOCUMENTS["references/market_templates.md"]):
        exec(compile(block, "market_templates.md", "exec"), namespace)  # noqa: S102 - the page is the definition
    return namespace


def test_every_registered_product_has_exactly_one_card():
    counted = collections.Counter(CARD_IDS)
    registered = set(registered_products())
    assert set(counted) == registered, (
        f"products with no card: {sorted(registered - set(counted))}; "
        f"cards for no product: {sorted(set(counted) - registered)}"
    )
    assert not [p for p, n in counted.items() if n > 1], "a product has more than one card"


@pytest.mark.parametrize(("page", "product", "body"), CARDS, ids=CARD_IDS)
def test_every_card_has_its_parts_in_order(page, product, body):
    places = [body.find(f"**{part}**") for part in CARD_PARTS]
    missing = [part for part, place in zip(CARD_PARTS, places) if place < 0]
    assert not missing, f"the {product} card in {page} lacks {missing}"
    assert places == sorted(places), f"the {product} card in {page} carries its parts out of order"
    assert f"<!-- generated:start {product} -->" in body, (
        f"the {product} card marks another product's region"
    )


@pytest.mark.parametrize(("page", "product", "body"), CARDS, ids=CARD_IDS)
def test_every_card_values_on_the_market_template_it_names(page, product, body, market_templates):
    line = TEMPLATE_LINE.search(body)
    assert line, f"the {product} card names no market template"
    base, *layers = [part.strip() for part in line.group(1).split("+")]
    assert base in market_templates["BASES"], f"the {product} card names an undefined base {base!r}"
    unknown = [layer for layer in layers if layer not in market_templates["LAYERS"]]
    assert not unknown, f"the {product} card names undefined layers {unknown}"
    blocks = FENCE.findall(body)
    assert blocks, f"the {product} card shows no construction"
    namespace = {"hlx": hlx, "dt": dt, "valuation": market_templates["valuation"]}
    exec(compile(blocks[0], f"{page}#{product}", "exec"), namespace)  # noqa: S102 - the card's own block
    trade = namespace["trade"]
    assert str(trade.product()) == product, f"the {product} card builds a {trade.product()}"
    # A market that lacks an input the product declares raises here, naming it.
    trade.npv(market_templates["compose"](line.group(1)))


@pytest.mark.parametrize("price", [None, 97.25, 100.0])
def test_bond_yield_uses_par_only_for_an_omitted_quote(price):
    ns = {}
    exec(FENCE.findall(DOCUMENTS["references/products/bonds.md"])[0], ns)  # noqa: S102 - skill example
    bond = hlx.products.fixed_rate_bond(
        "USD",
        dt.date(2025, 5, 15),
        dt.date(2035, 5, 15),
        coupon=0.045,
        frequency="Semiannual",
        day_count="ACT/ACT.ICMA",
        face=1_000_000,
    )
    result = ns["yield_from_clean"](bond, ns["valuation"], price)
    expected = 100.0 if price is None else price
    assert result["assumed_par"] is (price is None)
    assert result["clean_per_100"] == expected
    assert result["yield"] == bond.yield_(expected, ns["valuation"])


@pytest.mark.parametrize(
    "product", ["ZeroCouponBond", "VanillaSwap", "CreditDefaultSwap", "IndexCreditDefaultSwap"]
)
def test_default_risk_instructions_run_on_the_product(product, market_templates):
    body = next(body for _, name, body in CARDS if name == product)
    ns = {"hlx": hlx, "dt": dt, "valuation": market_templates["valuation"]}
    exec(FENCE.findall(body)[0], ns)  # noqa: S102 - product card
    market = market_templates["compose"](TEMPLATE_LINE.search(body).group(1))
    ns["book"] = hlx.Book([(product, ns["trade"], 1.0)], market=market)
    credit = "Credit" in product
    label = "CDS or CDS index risk" if credit else "bond or interest rate swap risk"
    row = next(
        line for line in DOCUMENTS["SKILL.md"].splitlines() if line.startswith(f"| {label} |")
    )
    exec("report = " + row.split("`")[1], ns)  # noqa: S102 - documented report call
    measures = set(ns["report"].to_dict()["measure"])
    assert measures == ({"CS01"} if credit else {"DV01", "DV01_BUCKETED"})


def test_every_market_template_named_in_the_skill_is_defined(market_templates):
    defined = set(market_templates["BASES"]) | set(market_templates["LAYERS"])
    table = DOCUMENTS["references/market_templates.md"].split("## Setup")[0]
    listed = set(re.findall(r"^\| `([A-Z][A-Z-]+)` \|", table, re.MULTILINE))
    assert listed == defined, (
        f"the table lists {sorted(listed)} and the page defines {sorted(defined)}"
    )
    named = {
        part.strip()
        for text in DOCUMENTS.values()
        for line in TEMPLATE_LINE.findall(text)
        for part in line.split("+")
    }
    assert named <= defined, f"templates named and not defined: {sorted(named - defined)}"


def test_every_card_states_its_fpml_route():
    elements = {
        name.lower()
        for name in re.findall(r"^### `(\w+)`$", DOCUMENTS["references/fpml.md"], re.MULTILINE)
    }
    assert len(elements) > 10, f"only {len(elements)} element sections found in the FpML reference"
    for page, product, body in CARDS:
        route = body[body.index("**FpML.**") : body.index("**Example.**")]
        anchors = re.findall(r"\]\(\.\./fpml\.md#(\w+)\)", route)
        assert anchors or "No FpML route." in route, (
            f"the {product} card in {page} states no FpML route"
        )
        assert set(anchors) <= elements, (
            f"the {product} card links FpML elements with no section: {sorted(set(anchors) - elements)}"
        )


def test_the_index_routes_every_card_and_no_other():
    index = DOCUMENTS["references/products.md"]
    targets = set(re.findall(r"\]\((products/[a-z]+\.md)#(\w+)\)", index))
    held = {(page.removeprefix("references/"), product.lower()) for page, product, _ in CARDS}
    assert targets == held, (
        f"cards the index does not route to: {sorted(held - targets)}; "
        f"index links with no card: {sorted(targets - held)}"
    )


@requires_checkout
def test_the_fpml_reference_lists_the_elements_the_reader_dispatches():
    FPML = DOCUMENTS["references/fpml.md"]
    reader = (EXAMPLES.resolve().parents[1] / "crates/helixrs/src/fpml/mod.rs").read_text()
    assert len(reader) >= 2000
    arms = reader[reader.index("match product.name() {") :]
    dispatched = set(re.findall(r'"(\w+)"', arms[: arms.index("other =>")]))
    assert len(dispatched) > 10, f"only {len(dispatched)} dispatch arms read from the FpML reader"
    documented = set(re.findall(r"^### `(\w+)`$", FPML, re.MULTILINE))
    assert documented == dispatched, (
        f"accepted and not documented: {sorted(dispatched - documented)}; "
        f"documented and not accepted: {sorted(documented - dispatched)}"
    )
    table = FPML[FPML.index("## Elements") : FPML.index("### `")]
    assert set(re.findall(r"^\| `(\w+)` \|", table, re.MULTILINE)) == dispatched, (
        "the element table and the reader differ"
    )


def test_catalogue_matches_installed_surface():
    import difflib

    docs = {k: v.decode() for k, v in manager.files(SKILL).items() if k.endswith(".md")}
    catalog = runpy.run_path(str(ROOT / "skills/catalogue.py"))
    for page in ("api", "examples", "recipes"):
        if page == "examples" and not catalog["EXAMPLES"].is_dir():
            continue
        expected = catalog[page]().splitlines()
        actual = docs[f"references/{page}.md"].splitlines()
        assert actual == expected, "\n".join(difflib.unified_diff(actual, expected))
    for page, text in catalog["products"]().items():
        expected, actual = text.splitlines(), docs[f"references/{page}"].splitlines()
        assert actual == expected, "\n".join(difflib.unified_diff(actual, expected))


@pytest.mark.parametrize("target", [".agents", ".claude"])
def test_installed_walkthrough(tmp_path, monkeypatch, target):
    import builtins
    import re
    import socket
    import sys

    import helixio as hlx

    manager.sync("install", "both", tmp_path)
    monkeypatch.chdir(tmp_path)

    # Walkthroughs must run with only the standard library and Helixio.
    allowed = sys.stdlib_module_names | {"helixio"}

    def standalone_import(module, *args, **kwargs):
        if module.partition(".")[0] not in allowed:
            pytest.fail(f"Walkthrough requires an external module: {module}")
        return __import__(module, *args, **kwargs)

    monkeypatch.setattr(socket.socket, "connect", lambda *_: pytest.fail("network access"))
    installed = manager.files(tmp_path / target / "skills" / "helixio")
    manager.validate(installed, SKILL)
    nested = [path for path in installed if path.startswith("references/products/")]
    assert len(nested) >= 7, f"only {len(nested)} product family pages were installed"
    for path, body in installed.items():
        if not path.endswith(".md"):
            continue
        namespace = {
            "__name__": "__skill__",
            "__builtins__": {**vars(builtins), "__import__": standalone_import},
        }
        try:
            for code in re.findall(r"```python\n(.*?)```", body.decode(), re.DOTALL):
                exec(compile(code, path, "exec"), namespace)  # noqa: S102 - execute shipped examples
        finally:
            hlx.set_data_source(None)
