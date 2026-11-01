# SPDX-License-Identifier: MIT
"""SingularityIndex training loop. Wires SingularityIndexNet only."""
import os
from collections import defaultdict
from contextlib import nullcontext

import torch
from torch.utils.data import DataLoader
from tqdm import tqdm

from lss_nn.criterion import SingularityIndexCriterion
from lss_nn.dataset import GearSingularityDataset, resolve_split_dir
from lss_nn.singularity_net import SingularityIndexNet


def _move_to_device(data, device):
    out = {}
    for key, value in data.items():
        if torch.is_tensor(value):
            out[key] = value.to(device)
        else:
            out[key] = value
    return out


def _build_optimizer(config, model):
    opt_type = config.optimizer.type
    lr = float(config.optimizer.lr)
    if opt_type == "Adam":
        return torch.optim.Adam(model.parameters(), lr=lr)
    if opt_type == "AdamW":
        weight_decay = float(getattr(config.optimizer, "weight_decay", 0.0))
        return torch.optim.AdamW(
            model.parameters(), lr=lr, weight_decay=weight_decay)
    if opt_type == "SGD":
        momentum = float(getattr(config.optimizer, "momentum", 0.0))
        weight_decay = float(getattr(config.optimizer, "weight_decay", 0.0))
        return torch.optim.SGD(
            model.parameters(), lr=lr, momentum=momentum,
            weight_decay=weight_decay)
    raise ValueError(f"Unknown optimizer.type: {opt_type}")


def _build_scheduler(config, optimizer):
    sche_type = getattr(config.scheduler, "type", None)
    if sche_type in (None, "", "none", "None"):
        return None
    if sche_type == "StepLR":
        return torch.optim.lr_scheduler.StepLR(
            optimizer,
            step_size=int(config.scheduler.step_size),
            gamma=float(config.scheduler.gamma),
        )
    raise ValueError(f"Unknown scheduler.type: {sche_type}")


class SingularityIndexTrainer:
    def __init__(self, config, data_root, device):
        self.config = config
        self.device = torch.device(device)
        self.data_root = data_root

        train_dir = resolve_split_dir(data_root, "train")
        if not os.path.isdir(train_dir):
            raise FileNotFoundError(f"Missing training directory: {train_dir}")
        print(" ==> loading train dataset")
        self.train_loader = DataLoader(
            GearSingularityDataset(train_dir, mode="train"),
            batch_size=None,
            shuffle=True,
        )

        eval_dir = os.path.join(data_root, "evaluate")
        self.evaluate_loader = None
        if os.path.isdir(eval_dir):
            print(" ==> loading evaluate dataset")
            self.evaluate_loader = DataLoader(
                GearSingularityDataset(eval_dir, mode="evaluate"),
                batch_size=None,
                shuffle=False,
            )

        self.model = SingularityIndexNet(config).to(self.device)
        self.optimizer = _build_optimizer(config, self.model)
        self.scheduler = _build_scheduler(config, self.optimizer)
        self.criterion = SingularityIndexCriterion(config)

        self.model_save_dir = os.path.join(data_root, "saved_models")
        os.makedirs(self.model_save_dir, exist_ok=True)

    def save_model(self, epoch):
        print(" ==> saving {} model".format(epoch))
        path = os.path.join(self.model_save_dir, "model_{}.pth".format(epoch))
        torch.save(self.model.state_dict(), path)

    def step(self, mode, epoch):
        if mode == "train":
            dataloader = self.train_loader
        elif mode == "evaluate":
            dataloader = self.evaluate_loader
        else:
            raise ValueError(f"Unknown step mode: {mode}")
        if dataloader is None:
            return

        n_total = len(dataloader.dataset)
        with torch.no_grad() if mode != "train" else nullcontext():
            total_loss_dic = defaultdict(float)
            for data in tqdm(dataloader):
                data = _move_to_device(data, self.device)
                geodesic, index = self.model(data)
                loss_dic = self.criterion(
                    geodesic_pred=geodesic,
                    index_pred=index,
                    geodesic=data["geodesic"],
                    index=data["index"],
                )
                loss = sum(loss_dic.values())
                if mode == "train":
                    loss.backward()
                    self.optimizer.step()
                    self.optimizer.zero_grad()
                with torch.no_grad():
                    for k, v in loss_dic.items():
                        total_loss_dic[k] += v.item() / n_total
            loss_sum = sum(total_loss_dic.values())
            print("Epoch {} - [{}], Loss: {:.4}".format(epoch, mode, loss_sum))
            if len(total_loss_dic) > 1:
                for key, value in total_loss_dic.items():
                    print("[{}] Loss: {:.4}".format(key, value))

    def train(self, total_epoch=100):
        save_every = int(self.config.epoch.save_every_epoch)
        eval_every = int(self.config.epoch.evaluate_every_epoch)
        for epoch in range(total_epoch + 1):
            self.model.train()
            self.optimizer.zero_grad()
            self.step(mode="train", epoch=epoch)
            if self.scheduler is not None:
                self.scheduler.step()
            if self.evaluate_loader is not None and (
                    epoch % eval_every == 0 or epoch == total_epoch):
                self.model.eval()
                self.step(mode="evaluate", epoch=epoch)
            if epoch and (epoch % save_every == 0 or epoch == total_epoch):
                self.save_model(epoch)
