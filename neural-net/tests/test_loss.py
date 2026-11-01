# SPDX-License-Identifier: MIT
"""Check the public loss formulas. Requires torch."""
import unittest

try:
    import torch
except ImportError:
    torch = None


@unittest.skipIf(torch is None, "torch is not installed")
class LossSpecTest(unittest.TestCase):
    def test_geodesic_rel_zero_gt_uses_eps(self):
        from lss_nn.criterion import GEO_EPS, geodesic_rel

        gt = torch.tensor([0.0, 1.0])
        pred = torch.tensor([0.5, 1.0])
        loss = geodesic_rel(pred, gt)
        expected = torch.mean(torch.abs(gt / (pred + GEO_EPS) - 1.0))
        self.assertFalse(torch.isnan(loss))
        self.assertTrue(torch.allclose(loss, expected))

    def test_index_ce_regular_weight_one(self):
        from lss_nn.criterion import index_cross_entropy

        logits = torch.zeros(4, 3)
        logits[:, 1] = 10.0
        target = torch.tensor([1, 1, 1, 1])
        loss = index_cross_entropy(logits, target, regular_class=1)
        self.assertFalse(torch.isnan(loss))
        self.assertLess(float(loss), 1.0)


if __name__ == "__main__":
    unittest.main()
