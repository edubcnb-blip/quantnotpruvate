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



def calibrate(prior, probabilities, minimum=30):
    """Fit Platt scaling only on prior out-of-fold predictions."""
    from sklearn.linear_model import LogisticRegression
    rows = [r for r in prior if MODEL in r]
    labels = np.array([r["actual"] for r in rows])
    if len(rows) < minimum or len(np.unique(labels)) < 2:
        return None
    def logits(values):
        p = np.clip(np.asarray(values, dtype=float), 1e-6, 1-1e-6)
        return np.log(p / (1-p)).reshape(-1, 1)
    model = LogisticRegression(C=.5, max_iter=1000, random_state=42)
    model.fit(logits([r[MODEL] for r in rows]), labels)
    return model.predict_proba(logits(probabilities))[:, 1]


def gated_weight(prior, minimum=60):
    """Select only from previously graded calibrated folds, never current outcomes."""
    rows = [r for r in prior if "TORCH_CALIBRATED" in r]
    if len(rows) < minimum:
        return 0.
    y = np.array([r["actual"] for r in rows])
    base = np.array([r["ADAPTIVE"] for r in rows])
    torch = np.array([r["TORCH_CALIBRATED"] for r in rows])
    scores = {w: float(np.mean(((1-w)*base + w*torch-y)**2))
              for w in (0., .05, .1, .2)}
    best = min(scores, key=scores.get)
    # Require a modest improvement; tie or tiny gains leave weight at zero.
    return best if scores[0.] - scores[best] >= .001 else 0.
