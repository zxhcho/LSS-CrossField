# SPDX-License-Identifier: MIT
"""SingularityIndexNet: geodesic head and index head."""
import torch.nn as nn

from lss_nn.diffusion_net import DiffusionNet
from lss_nn.mlp import MLP


class SingularityIndexNet(nn.Module):
    """DiffusionNet vertex embedding, then MLPs for geodesic distance and index logits.

    There is no size head. With no size supervision, λ_size = 0 and no size loss is computed.
    """

    def __init__(self, config, in_channels=None):
        super().__init__()
        hidden_dim = config.model.diffusion_net.C_width
        n_classes = config.model.diffusion_net.n_index_classes
        if in_channels is None:
            in_channels = int(config.model.in_channels)

        self.diffusion_net = DiffusionNet(
            C_in=in_channels,
            C_out=n_classes,
            N_block=config.model.diffusion_net.N_block,
            C_width=hidden_dim,
            outputs_at="vertices",
            use_reg_head=False,
        )
        self.geodesic_branch = MLP(
            sizes=[hidden_dim, 512, 256, 1], last_ac=False)
        self.index_branch = MLP(
            sizes=[hidden_dim, 512, 256, n_classes], last_ac=False)

    def forward(self, data_dict):
        feat_v = self.diffusion_net(**data_dict)
        geodesic = self.geodesic_branch(feat_v)
        index = self.index_branch(feat_v)
        return geodesic, index
