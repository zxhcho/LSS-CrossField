# SPDX-License-Identifier: MIT
"""SingularityIndex inference: write geodesic and index VTK."""
import os

import numpy as np
import torch
from torch.utils.data import DataLoader
from tqdm import tqdm

from lss_nn.dataset import (
    CLASS_TO_INDEX,
    GearSingularityDataset,
    list_npz_files,
)
from lss_nn.singularity_net import SingularityIndexNet
from lss_nn.trainer import _move_to_device
from lss_nn.vtk_io import write_vtk_with_attribute


def _resolve_weights(weights_path, config):
    if weights_path:
        return weights_path
    infer = getattr(config, "infer", None)
    if infer is not None:
        model_cfg = getattr(infer, "model", None)
        if model_cfg is not None:
            path = getattr(model_cfg, "path", "")
            if path:
                return path
    return None


class SingularityIndexInfer:
    def __init__(self, config, data_root, device, weights_path, out_dir=None):
        self.config = config
        self.device = torch.device(device)
        self.data_root = data_root
        resolved = _resolve_weights(weights_path, config)
        if not resolved:
            raise FileNotFoundError(
                "No weights path. Pass --weights, or set infer.model.path "
                "to a .pt or .pth under models/gear/."
            )
        if not os.path.isfile(resolved):
            raise FileNotFoundError(f"Weights file not found: {resolved}")
        self.weights_path = resolved

        if not os.path.isdir(data_root):
            raise FileNotFoundError(f"Missing inference data directory: {data_root}")
        if not list_npz_files(data_root):
            nested = os.path.join(data_root, "predict")
            if os.path.isdir(nested) and list_npz_files(nested):
                data_root = nested
            else:
                raise FileNotFoundError(f"No .npz in directory: {self.data_root}")

        self.predict_loader = DataLoader(
            GearSingularityDataset(data_root, mode="predict"),
            batch_size=None,
            shuffle=False,
        )
        self.out_dir = out_dir or os.path.join(self.data_root.rstrip("/"), "_out")
        os.makedirs(self.out_dir, exist_ok=True)

        self.model = SingularityIndexNet(config).to(self.device)
        state = torch.load(self.weights_path, map_location=self.device)
        if isinstance(state, dict) and "model_state_dict" in state:
            state = state["model_state_dict"]
        self.model.load_state_dict(state)
        self.model.eval()

    def infer(self):
        data_loader = self.predict_loader
        n_total = len(data_loader.dataset)
        with torch.no_grad():
            for i, data in tqdm(enumerate(data_loader), total=n_total):
                data = _move_to_device(data, self.device)
                geodesic, index_logits = self.model(data)
                stem = os.path.splitext(
                    os.path.basename(data_loader.dataset.file_names_list[i])
                )[0]
                verts = data["verts"].detach().cpu().numpy()
                faces = data["faces"].detach().cpu().numpy()

                geo_path = os.path.join(self.out_dir, f"{stem}_geodesic.vtk")
                write_vtk_with_attribute(
                    geo_path,
                    verts,
                    faces,
                    geodesic.detach().cpu().numpy().reshape(-1),
                    "geodesic",
                )

                class_id = torch.argmax(index_logits, dim=-1)
                index_values = class_id.detach().cpu().numpy().reshape(-1)
                mapped = np_class_to_index(index_values)
                idx_path = os.path.join(self.out_dir, f"{stem}_index.vtk")
                write_vtk_with_attribute(
                    idx_path, verts, faces, mapped, "index")


def np_class_to_index(class_ids):
    out = np.empty(class_ids.shape, dtype=np.int64)
    for i, cid in enumerate(class_ids.reshape(-1)):
        out.reshape(-1)[i] = CLASS_TO_INDEX[int(cid)]
    return out.reshape(class_ids.shape)
