"""Phase guides decide judgement calls and stop at authority gates; nothing is executed."""
import json
from pathlib import Path
import tempfile
import unittest

from gates import gate_rows
from integrity import digest, manifest_for
from scaffold import (ROOT, PHASE_GUIDES, DECISION_ANCHOR, DECISION_HEADING, decision_route, legacy_phase_template,
                      phase_contracts, pre_decision_guide, pre_decision_skill, render)
import update_operations as updater
from test_compact_phases import inputs

EXIT = '## Exit\n'
GATES = ('Authority gates still stop: spend beyond the agreed limits, merge, approve, ready, deploy, publish '
         'or label changes, the data boundary, the kill switch, waiving a required check, or anything policy.md '
         'does not already authorize.')
REVIEW = {'review': {'record_schema': 1, 'required_approvals': 1, 'independent': True}}


def section(guide):
    return guide[guide.index(DECISION_HEADING):guide.index(EXIT)]


class DecisionClassGuidanceTests(unittest.TestCase):
    def setUp(self):
        self.config, self.research = inputs(researched=True)
        self.files = render(self.config, self.research)

    def test_every_phase_guide_has_one_identical_section_before_exit(self):
        manifest = json.loads(self.files['manifest.json'])
        sections = set()
        for phase, name in PHASE_GUIDES.items():
            guide = self.files[name]
            self.assertEqual(guide.count(DECISION_HEADING), 1, phase)
            self.assertLess(guide.index(DECISION_HEADING), guide.index(EXIT), phase)
            sections.add(section(guide))
            self.assertEqual(manifest['contracts'][name], digest(guide))
            self.assertNotIn(DECISION_HEADING, pre_decision_guide(guide))
        self.assertEqual(len(sections), 1)

    def test_every_entrypoint_routes_to_the_section(self):
        for phase in PHASE_GUIDES:
            skill = self.files[f'.claude/skills/factory-{phase}/SKILL.md']
            self.assertEqual(skill.count(decision_route(phase)), 1, phase)
            self.assertIn(f'{PHASE_GUIDES[phase]}#{DECISION_ANCHOR}', skill)
            self.assertLess(skill.index(decision_route(phase)), skill.index('4. Return:'))
            self.assertNotIn(decision_route(phase), pre_decision_skill(skill, phase))

    def test_section_separates_classes_and_keeps_every_existing_stop(self):
        text = section(self.files['phase-intake-guide.md'])
        for phrase in (GATES, '**Decisions**', "this phase's returned handoff", 'pull request body repeats it',
                       'Every stop condition in policy.md and every approval or owner question this guide names explicitly also still applies.',
                       'If unsure which class applies, treat it as an authority gate.',
                       'never marks a check PASSED, WAIVED or NOT APPLICABLE', 'makes a required row optional',
                       'widens authority, budget or data boundary', 'smallest decision needed',
                       'Behave the same interactive and unattended; a next prompt or slash command is not an answer.',
                       'references/decision-classes.md'):
            self.assertIn(phrase, text)
        self.assertNotIn('Stop only', text)

    def test_reference_keeps_waivers_explicit_asks_and_actions_with_the_owner(self):
        text = (ROOT / 'references/decision-classes.md').read_text(encoding='utf-8')
        for phrase in ('## Judgement calls: decide, record, continue', '## Authority gates: stop as before',
                       '**Decisions**', 'stays NOT RUN', 'not consent', 'treat it as\nan authority gate',
                       'waiving or re-scoping a required check', 'same classification interactive and unattended',
                       "Intake's done-video trigger choice", 'high-risk critic verdicts',
                       'approval immediately before narration', 'unresolved required evidence',
                       'Intake, which runs before any task handoff exists'):
            self.assertIn(phrase, text)

    def test_guidance_adds_no_gates_and_legacy_sources_stay_frozen(self):
        rows = gate_rows(self.files['verification.md'])
        self.assertTrue(all(row['result'] == 'NOT RUN' for row in rows.values()))
        legacy = phase_contracts(self.research, legacy=True)
        for phase in PHASE_GUIDES:
            self.assertNotIn(DECISION_HEADING, legacy_phase_template(phase))
            self.assertNotIn(DECISION_HEADING, legacy[f'.claude/skills/factory-{phase}/SKILL.md'])
        for phase in ('intake', 'release', 'learn'):
            prior = (ROOT / 'scripts/fixtures' / f'pre_decision_classes_{phase}_guide.txt').read_text(encoding='utf-8')
            self.assertEqual(pre_decision_guide(self.files[PHASE_GUIDES[phase]]), prior)


class PriorFactoryMigrationTests(unittest.TestCase):
    """A pristine factory generated before the decision section keeps working with every migration."""

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / 'factory'
        files = render(*inputs())
        for phase, name in PHASE_GUIDES.items():
            files[name] = pre_decision_guide(files[name])
            skill = f'.claude/skills/factory-{phase}/SKILL.md'
            files[skill] = pre_decision_skill(files[skill], phase)
        for name in updater.PRE_REVIEW_RUNTIME:
            files['dashboard/' + name] = (ROOT / 'scripts/fixtures' / ('pre_review_' + name[:-3] + '.txt')).read_text(encoding='utf-8')
        files['manifest.json'] = json.dumps(manifest_for({n: b for n, b in files.items() if n != 'manifest.json'}))
        for name, body in files.items():
            path = self.root / name; path.parent.mkdir(parents=True, exist_ok=True); path.write_bytes(body.encode())
        self.prior = {name: body.encode() for name, body in files.items()}

    def rewrite(self, name, raw):
        (self.root / name).write_bytes(raw)
        target = self.root / 'manifest.json'; manifest = json.loads(target.read_bytes())
        manifest['contracts'][name] = digest(raw); target.write_bytes(json.dumps(manifest).encode())

    def test_review_adoption_accepts_prior_guides_and_appends_routing_to_their_own_bytes(self):
        _, old, new, _ = updater.prepare(self.root, REVIEW, review_workflow=True)
        for phase in ('verify', 'release'):
            name = PHASE_GUIDES[phase]
            self.assertEqual(old[name], self.prior[name])
            self.assertEqual(new[name], self.prior[name] + updater.REVIEW_ROUTE.encode())

    def test_review_adoption_accepts_a_crlf_prior_guide(self):
        name = PHASE_GUIDES['verify']
        self.rewrite(name, self.prior[name].replace(b'\n', b'\r\n'))
        _, _, new, _ = updater.prepare(self.root, REVIEW, review_workflow=True)
        self.assertEqual(digest(new[name]), digest(self.prior[name] + updater.REVIEW_ROUTE.encode()))

    def test_compact_migration_preserves_prior_guides_and_entrypoints(self):
        _, _, new, _ = updater.prepare(self.root, {}, compact_phases=True)
        for phase, name in PHASE_GUIDES.items():
            skill = f'.claude/skills/factory-{phase}/SKILL.md'
            self.assertEqual(new.get(name, self.prior[name]), self.prior[name])
            self.assertEqual(new.get(skill, self.prior[skill]), self.prior[skill])

    def test_customized_prior_guide_is_still_refused(self):
        name = PHASE_GUIDES['verify']
        self.rewrite(name, self.prior[name] + b'\nCustom project constraint.\n')
        with self.assertRaisesRegex(ValueError, 'Customized or missing review phase guide'):
            updater.prepare(self.root, REVIEW, review_workflow=True)
        with self.assertRaisesRegex(ValueError, 'Customized or unsupported phase guide'):
            updater.prepare(self.root, {}, compact_phases=True)


if __name__ == '__main__':
    unittest.main()
