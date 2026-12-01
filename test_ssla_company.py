import unittest

from evaluation import evaluate, evaluate_ssla


TASK = "ssla_company_defendants"


class CompanyDefendantsTest(unittest.TestCase):
    def test_issue_examples(self):
        for reference in ("Infoblox, Inc.", "Juniper Networks, Inc."):
            for correct in (reference, reference.replace(",", "")):
                with self.subTest(correct=correct):
                    self.assertEqual(evaluate(TASK, [correct], [reference]), 1.0)
            for wrong in ("Lincoln National Corporation", "Acme Holdings, Inc.", "Inc."):
                with self.subTest(reference=reference, wrong=wrong):
                    self.assertEqual(evaluate(TASK, [wrong], [reference]), 0.0)

    def test_complete_names(self):
        for wrong in ("Infoblox Inc. Ventures", "Infoblox LLC"):
            self.assertEqual(evaluate(TASK, [wrong], ["Infoblox, Inc."]), 0.0)
        self.assertEqual(evaluate(TASK, ["Alpha, INC Research Holdings"],
                                   ["INC Research Holdings, Alpha"]), 1.0)

    def test_former_names_stay_with_the_company(self):
        names = (
            "Meta Platforms, Inc. f/k/a Facebook, Inc.",
            "Arrowhead Pharmaceuticals, Inc. (f/k/a Arrowhead Research Corporation)",
            "Alpha, Inc. (f/k/a/ Beta, Inc.)",
        )
        for name in names:
            with self.subTest(name=name):
                self.assertEqual(evaluate(TASK, [name.replace(",", "")], [name]), 1.0)
                self.assertEqual(evaluate(TASK, [name], [name.replace(",", "")]), 1.0)
                self.assertEqual(evaluate(TASK, [name], [name + "\nOther LLC"]), 2/3)
        for incomplete in ("Facebook, Inc.", "Meta Platforms", "Meta Platforms Inc."):
            self.assertEqual(evaluate(TASK, [incomplete], [names[0]]), 0.0)

    def test_compound_corporate_suffix(self):
        reference = "Cemex, S.A.B. de C.V."
        self.assertEqual(evaluate(TASK, ["Cemex SAB de CV"], [reference]), 1.0)
        self.assertEqual(evaluate(TASK, ["Other, S.A.B. de C.V."], [reference]), 0.0)

    def test_reordered_multi_company_names(self):
        reference = "Alpha, Inc., Beta, L.L.C."
        self.assertEqual(evaluate(TASK, [", Beta LLC, ALPHA  INC.,"], [reference]), 1.0)
        self.assertEqual(evaluate(TASK, ["Beta LLC; Alpha Inc."], [reference]), 1.0)
        self.assertEqual(evaluate(TASK, ["Alpha Inc."], [reference]), 2/3)
        self.assertEqual(evaluate(TASK, ["Alpha Inc., Beta LLC"], ["Alpha, Inc."]), 2/3)

    def test_duplicate_prediction_and_micro_aggregation(self):
        self.assertEqual(evaluate(TASK, ["Acme, Acme"], ["Acme"]), 2/3)
        self.assertEqual(evaluate(TASK, ["Alpha, Beta", "Wrong"], ["Beta, Alpha", ""]), 4/5)
        self.assertEqual(evaluate(TASK, ["Beta", "Alpha"], ["Alpha", "Beta"]), 0.0)

    def test_empty_references_and_predictions(self):
        self.assertEqual(evaluate(TASK, ["Acme"], [""]), 0.0)
        self.assertEqual(evaluate(TASK, [""], ["Acme"]), 0.0)
        self.assertEqual(evaluate(TASK, [None], [float("nan")]), 1.0)
        self.assertEqual(evaluate(TASK, ["Inc."], [None]), 0.0)
        self.assertEqual(evaluate(TASK, ["", "Beta"], [None, "Beta"]), 1.0)

    def test_missing_prediction(self):
        with self.assertRaises(ValueError):
            evaluate(TASK, [], ["Infoblox, Inc."])

    def test_other_ssla_tasks_still_use_their_existing_scorer(self):
        gens, refs = ["Ada Smith, Bo Lee"], ["Ada Smith, Bo Lee"]
        self.assertEqual(evaluate("ssla_individual_defendants", gens, refs),
                         evaluate_ssla(gens, refs))


if __name__ == "__main__":
    unittest.main()
