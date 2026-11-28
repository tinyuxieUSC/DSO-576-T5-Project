from fractions import Fraction
import pandas as pd
from outreach.filters import estimate_scenarios


def test_scenario_rounding_matches_exact_ties_to_even():
    for total, percent in [(150, 7), (50, 7), (150, 1), (520, 1), (889, 60)]:
        valid = 469 if total == 889 else 0
        metrics = pd.DataFrame([dict(client='candidate', total_listens=total,
                                    with_recording_mbid=valid,
                                    missing_recording_mbid=total-valid)])
        row = estimate_scenarios(metrics, ['candidate'], percent / 100).iloc[0]
        needed = max(Fraction(0), Fraction(total * percent, 100) - valid)
        assert row.additional_tagged_listens == round(needed)
        minimum = int(row.minimum_additions_to_target)
        assert Fraction(valid + minimum, total) >= Fraction(percent, 100)
        assert minimum == 0 or Fraction(valid + minimum - 1, total) < Fraction(percent, 100)
