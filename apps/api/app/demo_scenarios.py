from app.models import EvidenceNote, Scenario


DEMO_SCENARIOS: dict[str, Scenario] = {
    "market-entry": Scenario(
        id="market-entry",
        title="Market Entry",
        accent="cyan",
        goal=(
            "Build a 90-day execution plan for launching a privacy-first AI meeting "
            "assistant into mid-market healthcare teams."
        ),
        sourceNotes=[
            EvidenceNote(
                id="ev-demo-healthcare-buying",
                title="Healthcare buyers require security review before pilot expansion",
                sourceType="demo",
                citation="Demo source note: Mid-market healthcare procurement interview synthesis, 2026.",
                summary="Security, HIPAA posture, and workflow integration are the common gates before paid expansion.",
                relevance="Prioritizes trust package, admin controls, and pilot design in the launch plan.",
                confidence=0.86,
            ),
            EvidenceNote(
                id="ev-demo-ai-assistant",
                title="AI meeting assistant adoption is highest when notes flow into existing systems",
                sourceType="demo",
                citation="Demo source note: Product analytics benchmark packet.",
                summary="Teams retain assistant usage when summaries automatically map to CRM, EHR-adjacent, or ticketing workflows.",
                relevance="Supports integration-first execution rather than a standalone chat-note experience.",
                confidence=0.82,
            ),
            EvidenceNote(
                id="ev-demo-pilot",
                title="Successful pilots need an explicit champion and measurement plan",
                sourceType="demo",
                citation="Demo source note: Enterprise pilot retrospective set.",
                summary="Pilots that name a champion, baseline manual effort, and define expansion criteria convert more reliably.",
                relevance="Shapes the validator's required success criteria and next actions.",
                confidence=0.88,
            ),
        ],
    ),
    "incident-response": Scenario(
        id="incident-response",
        title="Incident Response",
        accent="rose",
        goal=(
            "Create an executive-ready response plan for a suspected credential leak "
            "affecting a SaaS platform's enterprise customers."
        ),
        sourceNotes=[
            EvidenceNote(
                id="ev-demo-ir-clock",
                title="Customer trust drops when incident updates miss expected cadence",
                sourceType="demo",
                citation="Demo source note: Enterprise incident communications review.",
                summary="Enterprise customers expect a named owner, initial containment signal, and predictable update windows.",
                relevance="Drives the communications lane and executive checkpoint schedule.",
                confidence=0.9,
            ),
            EvidenceNote(
                id="ev-demo-credential",
                title="Credential incidents require coordinated reset, detection, and legal review",
                sourceType="demo",
                citation="Demo source note: SaaS security playbook excerpts.",
                summary="The response must combine token revocation, forced resets, anomaly hunts, and customer-specific evidence packs.",
                relevance="Prevents a narrow communications-only plan.",
                confidence=0.87,
            ),
            EvidenceNote(
                id="ev-demo-posture",
                title="Post-incident hardening should be visible to customers",
                sourceType="demo",
                citation="Demo source note: Customer advisory board feedback.",
                summary="Customers look for concrete control improvements, not only closure statements.",
                relevance="Adds remediation proof and customer success follow-up to final actions.",
                confidence=0.84,
            ),
        ],
    ),
    "cost-optimization": Scenario(
        id="cost-optimization",
        title="Cloud Cost",
        accent="emerald",
        goal=(
            "Design a cross-functional program to reduce cloud spend by 22% in two "
            "quarters without slowing product delivery."
        ),
        sourceNotes=[
            EvidenceNote(
                id="ev-demo-finops",
                title="FinOps programs need product-owned unit economics",
                sourceType="demo",
                citation="Demo source note: Cloud finance operating model benchmark.",
                summary="Savings persist when product teams own cost per customer, job, or transaction rather than central mandates only.",
                relevance="Informs owner model and metrics design.",
                confidence=0.85,
            ),
            EvidenceNote(
                id="ev-demo-commitments",
                title="Commitment discounts can backfire without usage forecasting",
                sourceType="demo",
                citation="Demo source note: Cloud procurement retrospective.",
                summary="Teams overbuy commitments when they negotiate before rightsizing and workload forecasting.",
                relevance="Sequences rightsizing and forecasting before commercial negotiations.",
                confidence=0.8,
            ),
            EvidenceNote(
                id="ev-demo-delivery",
                title="Developer friction undermines cost programs",
                sourceType="demo",
                citation="Demo source note: Platform engineering survey summary.",
                summary="Teams sustain savings when guardrails are embedded into CI, observability, and review workflows.",
                relevance="Protects delivery velocity while reducing spend.",
                confidence=0.83,
            ),
        ],
    ),
    "grant-proposal": Scenario(
        id="grant-proposal",
        title="Grant Sprint",
        accent="amber",
        goal=(
            "Produce a verified workback plan for a climate-tech research team "
            "submitting a federal grant in 14 days."
        ),
        sourceNotes=[
            EvidenceNote(
                id="ev-demo-grant-compliance",
                title="Grant submissions fail late when compliance artifacts are deferred",
                sourceType="demo",
                citation="Demo source note: Federal grant submission checklist review.",
                summary="Budget justifications, biosketches, data plans, and institutional approvals create the most late-cycle risk.",
                relevance="Moves compliance packet creation into the first three days.",
                confidence=0.89,
            ),
            EvidenceNote(
                id="ev-demo-climate-impact",
                title="Climate-tech reviewers reward measurable deployment impact",
                sourceType="demo",
                citation="Demo source note: Prior award abstract analysis.",
                summary="Strong applications connect technical milestones to quantified emissions, resilience, or adoption outcomes.",
                relevance="Strengthens proposal narrative and validation criteria.",
                confidence=0.81,
            ),
            EvidenceNote(
                id="ev-demo-review",
                title="Independent red-team review improves proposal clarity",
                sourceType="demo",
                citation="Demo source note: Research operations retrospective.",
                summary="A structured external review before final assembly catches unclear aims and missing evaluation logic.",
                relevance="Creates a formal validator checkpoint before submission.",
                confidence=0.86,
            ),
        ],
    ),
}


def get_scenario(scenario_id: str | None) -> Scenario | None:
    if not scenario_id:
        return None
    return DEMO_SCENARIOS.get(scenario_id)


def list_scenarios() -> list[Scenario]:
    return list(DEMO_SCENARIOS.values())
