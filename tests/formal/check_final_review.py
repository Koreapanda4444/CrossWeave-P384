"""Cross-check independent saved records in a fresh process; no expert-review claim."""
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
V=ROOT/'research/results/validation'


def main():
    def read(name):return json.loads((V/name).read_text())
    formal=read('formal-assumption-audit.json')
    for name,digest in formal['source_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,name
    assert formal['public_theorems']==229 and formal['private_helpers_transitively_checked']==8
    assert set(formal['allowed_trust_set'])=={'propext','Classical.choice','Quot.sound','Lean.ofReduceBool'}
    interp=read('three-language-interoperability.json')
    assert interp['aead_three_way_cases']==484 and interp['total_origin_destination_decryptions']==4356
    assert interp['distinct_implementation_decryptions']==2904 and interp['same_implementation_decryptions']==1452
    assert interp['cross_implementation_decryptions']==4356 and interp['legacy_cross_count_includes_self']
    assert interp['modified_tag_rejections']==1452 and len(interp['maximum_cases'])==6
    assert interp['maximum_python_attempt']['status']=='NOT_COMPLETED'
    rust=read('independent-rust-reference.json');assert rust['fixed_aead_records']==146 and not rust['C_FFI']
    native=read('platform-consumer-validation.json');assert len(native['local_matrix'])==4
    assert all(r['tests']==30 and r['failures']==0 for r in native['local_matrix'].values())
    memory=read('public-memory-assurance.json');assert memory['leak_runtime']=='UNAVAILABLE_PTRACE'
    assert all(r['tests']==29 and r['failures']==0 for r in memory['suites'].values())
    lifecycle=read('secret-lifecycle-assurance.json');assert lifecycle['instrumented_path_count']==132
    ci=read('assurance-ci-run.json');assert len(ci['jobs'])==7 and all(j['conclusion']=='success' for j in ci['jobs'])
    assert len([r for r in ci['reported_results'] if 'C_profiles' in r])==5
    leak=[r for r in ci['reported_results'] if 'leak_runtime' in r];assert len(leak)==1
    assert leak[0]['leak_runtime']=='AVAILABLE_NEGATIVE_CONTROL_DETECTED' and leak[0]['suites']['sanitize']['leak_detection']
    assert leak[0]['suites']['sanitize']['tests']==30
    for name in ('conditional-confidentiality.json','conditional-authenticity.json'):
        sec=read(name);assert sec['classification']=='CONDITIONAL' and sec['beta_value'] is None
        assert sec['full_round_security_bits'] is None and sec['practical_key_lifetime'] is None
        assert sec['not_machine_checked'] and sec['unresolved_obligations']
    result={'status':'passed','method':'separate-process reverse evidence cross-check plus documented internal proof/scope review',
            'review_categories':{'internal_manual':'performed','automated_cross_check':'passed',
                'independent_language_implementations':'C/Python/Rust functional agreement; same authoring process',
                'actual_external_expert':'not performed','peer_review_or_publication':'not established'},
            'decryption_count_reconciliation':{'matrix_total':4356,'distinct_implementation':2904,'self':1452},
            'count_reconciliation':'baseline public28; new packed-layout and lifecycle tests give current30; optional historical research suites not counted',
            'unresolved':['small quantitative beta bounds','fixedR security transfer','entire adaptive-game mechanization',
                          'whole C/compiler verification','physical leakage','external expert review','complete maximum Python run'],
            'closure_decision':'deferred until final clean verification and final pushed SHA CI',
            'evidence_ci_sha':ci['head_sha']}
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
