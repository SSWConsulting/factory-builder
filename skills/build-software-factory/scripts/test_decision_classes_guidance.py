"""Phase guides decide judgement calls and stop only at authority gates; nothing is executed."""
import json
import unittest

from gates import gate_rows
from integrity import digest
from scaffold import ROOT, PHASE_GUIDES, legacy_phase_template, phase_contracts, render
from test_compact_phases import inputs, without_decision_classes

HEADING = '## Judgement calls and authority gates\n'


class DecisionClassGuidanceTests(unittest.TestCase):
    def setUp(self):
        self.config, self.research = inputs(researched=True)
        self.files = render(self.config, self.research)

    def test_every_phase_guide_has_one_identical_section_before_exit(self):
        sections = set()
        for phase, name in PHASE_GUIDES.items():
            guide = self.files[name]
            self.assertEqual(guide.count(HEADING), 1, phase)
            self.assertLess(guide.index(HEADING), guide.index('## Exit\n'), phase)
            sections.add(guide[guide.index(HEADING):guide.index('## Exit\n')])
            manifest = json.loads(self.files['manifest.json'])
            self.assertEqual(manifest['contracts'][name], digest(guide))
        self.assertEqual(len(sections), 1)

    def test_section_separates_classes_and_keeps_authority_boundaries(self):
        guide = self.files['phase-intake-guide.md']
        text = guide[guide.index(HEADING):guide.index('## Exit\n')]
        for phrase in ('**Decisions**', 'pull request', 'interactive and unattended',
                       'not an answer', 'smallest decision', 'never marks a check PASSED, WAIVED or NOT APPLICABLE',
                       'makes a required row optional', 'widens authority, budget or data boundary',
                       'merge', 'deploy', 'kill switch', 'waiving a required check',
                       'references/decision-classes.md'):
            self.assertIn(phrase, text)
        self.assertNotIn(HEADING, without_decision_classes(guide))

    def test_reference_keeps_waivers_and_actions_with_the_owner(self):
        text = (ROOT / 'references/decision-classes.md').read_text(encoding='utf-8')
        for phrase in ('## Judgement calls: decide, record, continue', '## Authority gates: stop as before',
                       '**Decisions**', 'stays NOT RUN', 'not consent', 'treat it as\nan authority gate',
                       'waiving or re-scoping a required check', 'same classification interactive and unattended'):
            self.assertIn(phrase, text)

    def test_guidance_adds_no_gates_and_legacy_sources_stay_frozen(self):
        rows = gate_rows(self.files['verification.md'])
        self.assertTrue(all(row['result'] == 'NOT RUN' for row in rows.values()))
        legacy = phase_contracts(self.research, legacy=True)
        for phase in PHASE_GUIDES:
            self.assertNotIn(HEADING, legacy_phase_template(phase))
            self.assertNotIn(HEADING, legacy[f'.claude/skills/factory-{phase}/SKILL.md'])
        for phase in ('intake', 'release', 'learn'):
            prior = (ROOT / 'scripts/fixtures' / f'pre_decision_classes_{phase}_guide.txt').read_text(encoding='utf-8')
            self.assertEqual(without_decision_classes(self.files[PHASE_GUIDES[phase]]), prior)


if __name__ == '__main__':
    unittest.main()
