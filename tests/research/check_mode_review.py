"""A separate conditional-tag enumeration detects a missing fresh-entry premise."""

# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import command_arg as _command_arg
from fractions import Fraction
from tests.research import check_ideal_mode as check_ideal_mode
from research.common import structure_records as evidence
from research.aead import framing_lemmas as framing_lemmas
from research.aead import mode_bounds as mode_bounds


def run(tables=32):
    m=dict(input_model='independent8-bit toy tables, 6-bit coordinate transitions, latent uniform2-bit tag',p_tables=2*tables,q_tables=tables,
           finite_combination_cap=1<<18,planned_short_transcripts=2*tables*4*4*4*4)
    rec=evidence.Record('independent-mode-lemma-review',m)
    toy=check_ideal_mode.run(tables);framing=framing_lemmas.run();controls=mode_bounds.checks()
    conditional=[]
    for failures in range(4):
        remaining=[tag for tag in range(4) if tag>=failures]
        probability=Fraction(sum(tag==failures for tag in remaining),len(remaining))
        assert probability==Fraction(1,4-failures)
        if failures:assert probability>Fraction(1,4)
        conditional.append(dict(previous_failed_distinct_guesses=failures,remaining_tags=remaining,next_success=str(_command_arg(probability))))
    combinations=toy['completed_short_transcripts']+framing['exhaustive_transition_pairs']+framing['injective_external_frames']
    assert combinations<=1<<18 and toy['independently_seeded_p_tables']+toy['independently_seeded_q_tables']<=128
    return rec.finish(dict(result_kind='sample_observation',completed_count=combinations,toy=toy,independent_transition_predicate=framing,
                          formula_controls=controls,reused_tag_conditioning_counterexample=conditional,
                          first_invalid_proof_premise='A reused final tag after failed guesses is not a new uniform tag; constant1/4 per-attempt assertion fails already after one failed guess',
                          external_expert_review=False,
                          limitations=['Two separately implemented calculations provide internal cross-checks, not an external human proof review','Toy observations do not prove384-bit mode bounds','The failed-premise example is a latent-tag subgame, not a full-mode attack']))


if __name__=='__main__':
    d=run();evidence.save('research/results/phase3/mode-independent-review.json',d);print(d['completed_count'])
