"""Refit selected-epoch regularized Torch candidate on all earlier training data."""
import numpy as np
from sklearn.impute import SimpleImputer
from torch_challenger import fit_regularized, predict


def fit_export(x,y,dates):
    # Preprocessing for epoch selection must not see validation data.
    import pandas as pd
    import torch
    dates=pd.DatetimeIndex(pd.to_datetime(dates,utc=True))
    if len(y)<120: return None
    boundary=dates[int(.8*len(dates))]
    inner=dates<=boundary-pd.Timedelta(hours=24)
    if inner.sum()<80: return None
    inner_imputer=SimpleImputer(strategy="median",keep_empty_features=True,add_indicator=True).fit(x[inner])
    chosen=fit_regularized(inner_imputer.transform(x),y,dates)
    if chosen is None: return None
    net_info,audit=chosen
    # Reinitialize the exact chosen architecture; full training data now eligible.
    from copy import deepcopy
    from torch import nn
    imputer=SimpleImputer(strategy="median",keep_empty_features=True,add_indicator=True).fit(x)
    train=imputer.transform(x).astype(np.float32)
    # Missingness indicators can differ; reconstruct the same architecture for the full width.
    cls=type(net_info[0])
    mean=train.mean(axis=0); scale=train.std(axis=0); scale[scale<1e-6]=1
    inputs=torch.from_numpy((train-mean)/scale); labels=torch.from_numpy(np.asarray(y,dtype=np.float32)).reshape(-1,1)
    with torch.random.fork_rng(devices=[]):
        torch.manual_seed(42); net=cls(train.shape[1])
        optimizer=torch.optim.AdamW(net.parameters(),lr=.003,weight_decay=.03)
        loss_fn=nn.BCEWithLogitsLoss()
        for _ in range(audit["selected_epoch"]):
            net.train()
            for i in torch.randperm(len(y)).split(128):
                optimizer.zero_grad(); loss=loss_fn(net(inputs[i]),labels[i]); loss.backward(); optimizer.step()
        net.eval()
    weights={k:v.detach().cpu().numpy().copy() for k,v in net.state_dict().items()}
    return dict(imputer=imputer,mean=mean,scale=scale,weights=weights), {**audit,"refit_games":len(y),"mode":"TRACK_ONLY"}


def predict_export(model,test):
    from scipy.special import expit
    x=np.clip((model["imputer"].transform(test).astype(np.float32)-model["mean"])/model["scale"],-5,5)
    w=model["weights"]
    linear=x@w["linear.weight"].T+w["linear.bias"]
    hidden=np.tanh(x@w["hidden.0.weight"].T+w["hidden.0.bias"])
    return expit((linear+hidden@w["hidden.3.weight"].T+w["hidden.3.bias"]).reshape(-1))


def refit_predict(x,y,dates,test):
    fitted=fit_export(x,y,dates)
    if fitted is None: return None
    model,audit=fitted
    return predict_export(model,test),audit

