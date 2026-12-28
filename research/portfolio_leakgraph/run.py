"""Measured lab WDS leak detection benchmark; independent experimental runs, not field validation."""
import argparse, hashlib, json, zipfile
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
import sklearn
from sklearn.base import clone
from sklearn.ensemble import ExtraTreesClassifier, HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import balanced_accuracy_score, f1_score, confusion_matrix, average_precision_score, roc_auc_score

MD5 = "4ac57517151a5958ebc2226954254f8d"
SHA = "d1452c4a311f2c3132ddda1b78caab4c782f5c658553c5e32266cee230db459c"
SENSORS = ["Pressure 1 Out","Pressure 2 Out","Pressure 3 In","Pressure 4 In"]+[f"Water Flow {i}" for i in range(1,5)]
RUNS = [f"Leakage/LeakEvent{i}.xlsx" for i in (1,2,3)]
STRESS = ["Clean/CleanData.xlsx","Cyberattack/CyberEvent1-4.xlsx"]+[f"Sensor Failure/SensorEvent{i}.xlsx" for i in (1,23,45,67)]

def features(d):
    x=d[SENSORS].astype(float)
    # Strictly causal within a workbook. No time interval inferred from row number.
    a=x.rolling(10,min_periods=1).mean().add_suffix("_mean10")
    b=x.diff().fillna(0).add_suffix("_diff1")
    return pd.concat([x,a,b],axis=1)

def read(root, rel):
    d=pd.read_excel(root/rel)
    if d[SENSORS+["Labels"]].isna().any().any() or not set(d.Labels.unique())<={0,1}:
        raise ValueError(f"unusable values in {rel}")
    return features(d),d.Labels.astype(int).to_numpy()

def score(y,p):
    pred=(p>=.5).astype(int); tn,fp,fn,tp=confusion_matrix(y,pred,labels=[0,1]).ravel()
    return {"balanced_accuracy":float(balanced_accuracy_score(y,pred)),"f1":float(f1_score(y,pred,zero_division=0)),
        "auroc":float(roc_auc_score(y,p)), "average_precision":float(average_precision_score(y,p)),
        "recall":float(tp/(tp+fn)),"false_positive_rate":float(fp/(fp+tn)),
        "confusion_matrix":[[int(tn),int(fp)],[int(fn),int(tp)]]}

def main(archive,out):
    content=archive.read_bytes()
    if hashlib.md5(content).hexdigest()!=MD5 or hashlib.sha256(content).hexdigest()!=SHA:
        raise ValueError("archive checksum mismatch")
    root=archive.parent/"official"
    with zipfile.ZipFile(archive) as z:
        for rel in RUNS+STRESS:
            member="WDSEventDB/"+rel
            # Explicit known paths only.
            path=root/member;path.parent.mkdir(parents=True,exist_ok=True)
            path.write_bytes(z.read(member))
    root=root/"WDSEventDB";out.mkdir(parents=True,exist_ok=True)
    data={rel:read(root,rel) for rel in RUNS+STRESS}
    train,val,test=[data[k] for k in RUNS]
    candidates={"logistic":make_pipeline(StandardScaler(),LogisticRegression(class_weight="balanced",max_iter=1500,random_state=42)),
        "extra_trees":ExtraTreesClassifier(n_estimators=180,min_samples_leaf=4,class_weight="balanced",random_state=42,n_jobs=2),
        "hgb":HistGradientBoostingClassifier(max_leaf_nodes=15,min_samples_leaf=20,max_iter=150,class_weight="balanced",random_state=42)}
    validation={};fitted={}
    for name,m in candidates.items():
        m.fit(*train)
        validation[name]=score(val[1],m.predict_proba(val[0])[:,1])
    selected=max(validation,key=lambda name:validation[name]["balanced_accuracy"])
    fullX=pd.concat([train[0],val[0]],ignore_index=True);fully=np.concatenate([train[1],val[1]])
    for name,m in candidates.items():
        m.fit(fullX,fully);fitted[name]=m
        joblib.dump({"model":m,"features":list(fullX.columns),"role":"lab leak advisory research only"},out/(name+".joblib"),compress=3)
    results={name:score(test[1],m.predict_proba(test[0])[:,1]) for name,m in fitted.items()}
    y=test[1];p=np.repeat(float(fully.mean()),len(y))
    results["training_prevalence_baseline"]=score(y,p)
    # Non-leak workbook categories: use alarm rate, no assumption that a fault label is a leak.
    stress={}
    for rel in STRESS:
        X,y=data[rel];alarm=fitted[selected].predict_proba(X)[:,1]>=.5
        stress[rel]={"rows":len(X),"alarm_fraction_all":float(alarm.mean()),"alarm_fraction_label0":float(alarm[y==0].mean()),
            "alarm_fraction_label1":float(alarm[y==1].mean()) if (y==1).any() else None}
    # Replay scores on held-out run after restore and count label episodes; no seconds inferred.
    m_restore=joblib.load(out/(selected+".joblib"))["model"]
    pred=m_restore.predict_proba(test[0])[:,1]
    assert np.allclose(pred,fitted[selected].predict_proba(test[0])[:,1])
    result={"dataset":"WDSEventDB official measured instrumented water-network testbed, DOI 10.5281/zenodo.17547955, CC BY 4.0",
      "archive_sha256":SHA,"archive_md5":MD5,"files":{rel:{"rows":len(x),"positive_labels":int(y.sum()),"sha256":hashlib.sha256((root/rel).read_bytes()).hexdigest()} for rel,(x,y) in data.items()},
      "total_rows":sum(len(x) for x,y in data.values()),"leakage_workbook_rows":sum(len(data[k][0]) for k in RUNS),
      "features":list(fullX.columns),"protocol":"LeakEvent1 train, LeakEvent2 validation, refit 1+2, LeakEvent3 separate held-out experimental run; only pressure/flow plus causal row-level features; control settings and labels excluded. All stress workbooks excluded from fitting and selection. Threshold 0.5 fixed.",
      "validation":validation,"selected_on_validation":selected,"test":results,"non_leak_stress":stress,
      "runtime":{"numpy":np.__version__,"pandas":pd.__version__,"sklearn":sklearn.__version__},
      "limits":"Only three leakage runs on one physical testbed. No locations or topology labels; no graph localization, field utility proof or calibrated operating false alarm guarantees. Label1 in other event categories is not a leak label. Do not equate workbook rows with independent observations or infer seconds."}
    (out/"results.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    print(json.dumps({"total_rows":result["total_rows"],"selected":selected,"test":results[selected],"stress":stress},indent=2))
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("archive",type=Path);p.add_argument("out",type=Path);a=p.parse_args();main(a.archive,a.out)
