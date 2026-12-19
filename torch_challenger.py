"""Small CPU-only PyTorch challenger for chronological team-outcome research."""
import numpy as np

MODEL = "TORCH_MLP"
MIN_GAMES = 80


def fit(x, y):
    """Return a fitted model or None for insufficient data. No inference fallback."""
    x = np.asarray(x, dtype=np.float32)
    y = np.asarray(y, dtype=np.float32)
    if len(y) < MIN_GAMES or len(np.unique(y)) < 2:
        return None
    if x.ndim != 2 or len(x) != len(y) or not np.isfinite(x).all():
        raise ValueError("Invalid Torch training features")
    if not np.isin(y, [0, 1]).all():
        raise ValueError("Invalid binary outcome labels")
    import torch
    from torch import nn
    torch.set_num_threads(1)
    mean = x.mean(axis=0)
    scale = x.std(axis=0)
    scale[scale < 1e-6] = 1
    inputs = torch.from_numpy((x - mean) / scale)
    targets = torch.from_numpy(y).reshape(-1, 1)
    with torch.random.fork_rng(devices=[]):
        torch.manual_seed(42)
        net = nn.Sequential(nn.Linear(x.shape[1], 32), nn.ReLU(),
                            nn.Linear(32, 16), nn.ReLU(), nn.Linear(16, 1))
        optimizer = torch.optim.AdamW(net.parameters(), lr=.003, weight_decay=.01)
        loss_fn = nn.BCEWithLogitsLoss()
        net.train()
        for _ in range(30):
            for indices in torch.randperm(len(y)).split(128):
                optimizer.zero_grad()
                loss = loss_fn(net(inputs[indices]), targets[indices])
                loss.backward()
                optimizer.step()
        net.eval()
    return net, mean, scale


def predict(model, x):
    import torch
    net, mean, scale = model
    x = np.asarray(x, dtype=np.float32)
    if x.ndim != 2 or x.shape[1] != len(mean) or not np.isfinite(x).all():
        raise ValueError("Invalid Torch inference features")
    with torch.inference_mode():
        p = torch.sigmoid(net(torch.from_numpy((x - mean) / scale))).numpy().ravel()
    if not np.isfinite(p).all():
        raise ValueError("Non-finite Torch prediction")
    return p
