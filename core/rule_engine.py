# core/rule_engine.py

class RuleEngine:
    
    def evaluate_bidder(self, evidence_list, criteria):
        """Evaluate all evidence and produce final verdict"""
        criterion_results = []
        has_manual_review = False
        has_ineligible = False
        eligible_count = 0
        
        for evidence in evidence_list:
            verdict = evidence['verdict']
            criterion_results.append({
                "criterion_id": evidence['criterion_id'],
                "criterion_name": evidence.get('criterion_name', evidence['criterion_id']),
                "verdict": verdict,
                "explanation": evidence['explanation'],
                "source_document": evidence.get('source_document'),
                "value_display": evidence.get('value_display'),
                "confidence": evidence.get('confidence', 0)
            })
            
            if verdict == "MANUAL_REVIEW":
                has_manual_review = True
            elif verdict == "NOT_ELIGIBLE":
                has_ineligible = True
            elif verdict == "ELIGIBLE":
                eligible_count += 1
        
        if has_manual_review:
            overall = "MANUAL_REVIEW"
            overall_reason = "One or more criteria require manual verification"
        elif has_ineligible:
            overall = "NOT_ELIGIBLE"
            failed = [r['criterion_name'] for r in criterion_results if r['verdict'] == "NOT_ELIGIBLE"]
            overall_reason = f"Fails on: {', '.join(failed)}"
        else:
            overall = "ELIGIBLE"
            overall_reason = "Meets all mandatory criteria"
        
        return {
            "bidder_id": None,
            "overall_verdict": overall,
            "overall_reason": overall_reason,
            "eligible_criteria": eligible_count,
            "total_criteria": len(evidence_list),
            "criterion_results": criterion_results,
            "summary": overall_reason
        }