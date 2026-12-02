"""Classical ML + neural-network baseline. No generative AI API is used."""
from pathlib import Path
import numpy as np, joblib
from sklearn.ensemble import RandomForestRegressor
from sklearn.neural_network import MLPRegressor
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error
import pandas as pd
BASE=Path(__file__).resolve().parent
RF=BASE/"random_forest.joblib"; NN=BASE/"neural_network.joblib"
def train_models():
 cats=["study","business","work","personal","health"]
 data=[]
 for ci,cat in enumerate(cats):
  for urgency in range(1,6):
   for complexity in range(1,6):
    for energy in range(1,4):
     base={"study":45,"business":75,"work":65,"personal":30,"health":25}[cat]
     data.append((cat,urgency,complexity,energy,base+urgency*7+complexity*12+(4-energy)*5+((urgency*complexity)%5)*4))
 X=pd.DataFrame(data,columns=["category","urgency","complexity","energy"]); y=X.pop("target") if "target" in X else np.array([r[-1] for r in data])
 prep=ColumnTransformer([("cat",OneHotEncoder(handle_unknown="ignore"),["category"]),("num","passthrough",["urgency","complexity","energy"])])
 a,b,c,d=train_test_split(X,y,test_size=.2,random_state=42)
 rf=Pipeline([("prep",prep),("model",RandomForestRegressor(n_estimators=150,random_state=42))])
 nn=Pipeline([("prep",prep),("model",MLPRegressor(hidden_layer_sizes=(64,32),max_iter=1500,early_stopping=True,random_state=42))])
 rf.fit(a,c); nn.fit(a,c); joblib.dump(rf,RF); joblib.dump(nn,NN)
 return {"status":"trained","rows":len(X),"rf_mae_synthetic":round(mean_absolute_error(d,rf.predict(b)),2),"nn_mae_synthetic":round(mean_absolute_error(d,nn.predict(b)),2),"warning":"Evaluasi hanya pada data sintetis, bukan validasi performa nyata."}
def estimate_task(category,priority,complexity=3):
 urg={"critical":5,"high":4,"medium":3,"low":1}.get(priority,3); energy=2
 row=pd.DataFrame([{"category":category,"urgency":urg,"complexity":complexity,"energy":energy}])
 if RF.exists() and NN.exists():
  x=float(joblib.load(RF).predict(row)[0]); y=float(joblib.load(NN).predict(row)[0]); val=max(10,round((x+y)/2))
  return {"minutes":val,"models":"Random Forest + MLP Neural Network","note":"Estimasi model; kalibrasikan dengan durasi aktual."}
 base={"study":45,"business":75,"work":65,"personal":30,"health":25}.get(category,45)
 return {"minutes":base+urg*7+complexity*12+10,"models":"baseline heuristic","note":"Klik train models untuk melatih model ML dan neural network demonstrasi."}
def recommend_schedule(tasks,events):
 # Safe baseline: suggests prioritized task queue; does not mutate calendar.
 locked=[e["title"] for e in events if e.get("locked")]
 ordered=sorted(tasks,key=lambda t:({"critical":0,"high":1,"medium":2,"low":3}.get(t["priority"],2),t.get("due_date") or "9999"))
 return {"locked_events":locked,"suggested_order":[{"task":t["title"],"priority":t["priority"],"estimated_minutes":t["estimated_minutes"],"due_date":t["due_date"]} for t in ordered[:10]],"message":"Saran urutan kerja saja. Tidak ada agenda yang dipindahkan atau dibuat otomatis."}
