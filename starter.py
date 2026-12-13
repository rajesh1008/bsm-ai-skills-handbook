from fractions import Fraction

cohort, recall, transfer, both = 20, 18, 12, 10
assert recall + transfer - both <= cohort
transfer_given_recall = Fraction(both, recall)
recall_given_transfer = Fraction(both, transfer)
assert (transfer_given_recall, recall_given_transfer) == (Fraction(5, 9), Fraction(5, 6))
print(f"Transfer among recall passers {float(100*transfer_given_recall):.1f}%; recall among transfer passers {float(100*recall_given_transfer):.1f}%")
