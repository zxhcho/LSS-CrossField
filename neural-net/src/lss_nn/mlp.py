# SPDX-License-Identifier: MIT
"""Small MLP for the geodesic and index heads. FC and MLP only, from GeometryLearning model.utils.layer."""
import torch.nn as nn
import torch.nn.functional as F


class FC(nn.Module):
    def __init__(self, input_dim, output_dim, with_bn=False, with_ac=True):
        super().__init__()
        self.fc = nn.Linear(input_dim, output_dim)
        self.with_bn = with_bn
        self.with_ac = with_ac
        if with_bn:
            self.bn = nn.BatchNorm1d(output_dim)

    def forward(self, x):
        x = self.fc(x)
        if self.with_bn:
            dim_x = len(x.shape)
            if dim_x == 2:
                x = self.bn(x)
            elif dim_x == 3:
                x = self.bn(x.transpose(1, 2)).transpose(1, 2)
        if self.with_ac:
            x = F.relu(x, inplace=True)
        return x


class MLP(nn.Module):
    def __init__(self, sizes=None, last_ac=False):
        super().__init__()
        if sizes is None:
            sizes = []
        assert len(sizes) >= 2
        self.reg_layers = nn.ModuleList()
        for i in range(len(sizes) - 2):
            self.reg_layers.append(FC(sizes[i], sizes[i + 1], with_ac=True))
        self.reg_layers.append(FC(sizes[-2], sizes[-1], with_ac=last_ac))

    def forward(self, x):
        for layer in self.reg_layers:
            x = layer(x)
        return x
