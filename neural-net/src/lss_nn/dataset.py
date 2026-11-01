# SPDX-License-Identifier: MIT
"""Load packed gear npz: verts, faces, feature/HKS, geodesic, index, and Laplace operators.

Index classes match the packer: {-2,-1} → 0 (singularity), 0 → 1 (regular), +2 → 2 (singularity).
"""
import os

import numpy as np
import torch
from torch.utils.data import Dataset

from lss_nn.diffusion_net import compute_hks_autoscale, compute_operators
from lss_nn.operators import has_operator_keys, load_op_cache

# Map used when packing. CLASS_TO_INDEX writes raw indices back to VTK.
INDEX_TO_CLASS = {-2: 0, -1: 0, 0: 1, 2: 2}
CLASS_TO_INDEX = {0: -2, 1: 0, 2: 2}
PACKED_CLASSES = {0, 1, 2}
RAW_INDICES = {-2, -1, 0, 2}
REGULAR_CLASS = 1
HKS_COUNT = 16


def list_npz_files(directory):
    if not os.path.isdir(directory):
        return []
    names = []
    for name in sorted(os.listdir(directory)):
        if name.endswith(".npz") and os.path.isfile(os.path.join(directory, name)):
            names.append(os.path.join(directory, name))
    return names


def resolve_split_dir(data_root, split):
    """Prefer {data_root}/{split}. If split is train and the root itself contains npz, use the root."""
    split_dir = os.path.join(data_root, split)
    if os.path.isdir(split_dir):
        return split_dir
    if split == "train":
        direct = list_npz_files(data_root)
        if direct:
            return data_root
    return split_dir


def _to_class_ids(index):
    values = np.asarray(index).reshape(-1)
    unique = set(int(v) for v in np.unique(values))
    if unique.issubset(PACKED_CLASSES):
        return values.astype(np.int64)
    mapped = np.empty_like(values, dtype=np.int64)
    for i, v in enumerate(values):
        iv = int(v)
        if iv not in INDEX_TO_CLASS:
            raise ValueError(
                f"Cannot map index value {iv}. Expected packed class {sorted(PACKED_CLASSES)} "
                f"or raw index {sorted(RAW_INDICES)}"
            )
        mapped[i] = INDEX_TO_CLASS[iv]
    return mapped


def _tensors_from_npz(npz_path, mode, hks_count=HKS_COUNT):
    npz_data = np.load(npz_path, allow_pickle=True)
    ftype = torch.float32
    itype = torch.long

    if has_operator_keys(npz_data):
        data = load_op_cache(npz_path, load_feat=False)
    else:
        verts = torch.from_numpy(np.asarray(npz_data["verts"])).to(dtype=ftype)
        faces = torch.from_numpy(np.asarray(npz_data["faces"])).to(dtype=itype)
        frames, massvec, L, evals, evecs, gradX, gradY = compute_operators(
            verts, faces, k_eig=128)
        data = {
            "verts": verts,
            "faces": faces,
            "frames": frames.to(dtype=ftype),
            "massvec": massvec.to(dtype=ftype),
            "evals": evals.to(dtype=ftype),
            "evecs": evecs.to(dtype=ftype),
            "L": L.to(dtype=ftype),
            "gradX": gradX.to(dtype=ftype),
            "gradY": gradY.to(dtype=ftype),
        }

    if "feature" in npz_data.files:
        data["feature"] = torch.from_numpy(
            np.asarray(npz_data["feature"])).to(dtype=ftype)
    else:
        data["feature"] = compute_hks_autoscale(
            data["evals"], data["evecs"], count=hks_count)

    if mode != "predict":
        if "geodesic" not in npz_data.files or "index" not in npz_data.files:
            raise KeyError(
                f"{npz_path} is missing geodesic or index (train and eval need supervision fields)"
            )
        data["geodesic"] = torch.from_numpy(
            np.asarray(npz_data["geodesic"])).to(dtype=ftype)
        data["index"] = torch.from_numpy(
            _to_class_ids(npz_data["index"])).to(dtype=itype)
    return data


class GearSingularityDataset(Dataset):
    def __init__(self, root_dir, mode="train", hks_count=HKS_COUNT):
        super().__init__()
        self.root_dir = root_dir
        self.mode = mode
        self.hks_count = hks_count
        self.file_names_list = list_npz_files(root_dir)
        if not self.file_names_list:
            raise FileNotFoundError(
                f"No .npz in directory: {root_dir}"
            )
        self.min_index = CLASS_TO_INDEX[0]
        self.data_list = []
        for path in self.file_names_list:
            self.data_list.append(_tensors_from_npz(path, mode, hks_count))

    def __len__(self):
        return len(self.data_list)

    def __getitem__(self, idx):
        return self.data_list[idx]
