"""Conservation and verdict checks for the consolidated foundation report."""
from collections import defaultdict
import unittest

from foundation_report import conclusion, weight_groups
from foundation_segments import factors, formula_text


class FoundationReportTests(unittest.TestCase):
    def test_grouping_preserves_each_load_case_without_hiding_small_layers(self):
        ledger=[
            dict(label='Nosná stěna 1.NP',case='G',force_kN=12.),
            dict(label='Zakládací řada zdiva 1.NP',case='G',force_kN=.6),
            dict(label='Finální podlahová vrstva nad 1.PP',case='G',force_kN=.4),
            dict(label='Podlahový EPS nad 1.PP',case='G',force_kN=.03),
            dict(label='Schodišťová ramena',case='G',force_kN=1.),
            dict(label='Schodišťová ramena',case='Q',force_kN=3.),
            dict(label='Náhradní zatížení střechou',case='G',force_kN=19.62),
        ]
        def sums(items):
            result=defaultdict(float)
            for item in items:result[item['case']]+=item['force_kN']
            return result
        grouped=weight_groups(ledger)
        self.assertEqual(sums(grouped),sums(ledger))
        stairs=[item for item in grouped if item['label']=='Schodiště a podesty']
        self.assertEqual({i['case']:i['force_kN'] for i in stairs},{'G':1.,'Q':3.})

    def test_pressure_verdict_can_fail_and_uses_actual_footing_width(self):
        row=dict(width_m=.9,total_kN=120.83,pressure_kPa=120.83/.9,
                 utilization_percent=120.83/.9/1.5)
        text=conclusion(row,dict(window_m=1.))
        self.assertIn('90 cm vyhovuje',text)
        self.assertIn('134,3 kPa',text)
        row.update(total_kN=150.,pressure_kPa=150./.9,utilization_percent=150./.9/1.5)
        text=conclusion(row,dict(window_m=1.))
        self.assertIn('90 cm nevyhovuje',text)
        self.assertNotIn('90 cm vyhovuje',text)

    def test_roof_mass_formula_is_a_line_load_not_a_concrete_volume(self):
        row=dict(label='Náhradní zatížení střechou',force_kN=19.62,kg_per_m=2000.)
        values,rule=factors(row)
        product=1.
        for value in values:product*=value
        self.assertAlmostEqual(product,19.62)
        self.assertEqual(rule,'m × g / 1000')
        self.assertEqual(formula_text(row),'2000 × 9,81 / 1000')


if __name__=='__main__':unittest.main()
