"""Lời giải các phần lập trình LAB1 – Đặng Minh Bảo, 6451071002."""
from pathlib import Path
import re, time, warnings
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.preprocessing import MinMaxScaler
from mlxtend.frequent_patterns import apriori, fpgrowth, association_rules

ROOT=Path(__file__).resolve().parent
DATA=ROOT/'data'; OUT=ROOT/'results'; OUT.mkdir(exist_ok=True)
plt.rcParams['figure.dpi']=130

def student(): print('Đặng Minh Bảo - 6451071002')
def savefig(name): plt.tight_layout(); plt.savefig(OUT/name,bbox_inches='tight'); plt.close()
def titanic():
 student(); d=pd.read_csv(DATA/'titanic.csv'); print('Phân loại thuộc tính: nominal=sex/embarked/name; ordinal=pclass; binary=survived; ratio=age/fare/sibsp/parch.'); print('Kích thước:',d.shape); print(d.info()); print(d.describe(include='all').T.to_string())
 print('\n5 cột thiếu nhiều nhất:\n',d.isna().sum().sort_values(ascending=False).head(5))
 d['age_band']=pd.cut(d.age,[0,10,18,22,27,33,40,66,np.inf],labels=False,include_lowest=True)
 fig,ax=plt.subplots(figsize=(8,4));
 for sex,g in d.groupby('sex'): ax.plot(g.groupby('age_band',observed=True).survived.mean(),marker='o',label=sex)
 ax.set(xlabel='Age group (8 bins)',ylabel='Survival rate',title='Survival by age and sex');ax.legend(); savefig('titanic_age_sex_survival.png')
 fig,ax=plt.subplots(figsize=(8,4)); d.groupby(['embarked','pclass','sex'],observed=True).survived.mean().unstack('sex').plot(kind='bar',ax=ax); ax.set(ylabel='Survival rate',title='Survival by port, class and sex');savefig('titanic_embarked_class.png')
 d['family_size']=d.sibsp+d.parch; print('Đi một mình:',int((d.family_size==0).sum()),'Đi cùng:',int((d.family_size>0).sum()))
 bins=pd.cut(d.age,[0,20,40,60],right=True); d['age_bin']=bins; d['age_smoothed']=d.age.groupby(bins,observed=False).transform('mean'); print('Tuổi sau chia nhóm và làm trơn:\n',d[['age','age_bin','age_smoothed']].dropna().head().to_string(index=False))
 fig,ax=plt.subplots(figsize=(7,4)); d.groupby('family_size').survived.mean().plot(kind='bar',ax=ax);ax.set(xlabel='Family members aboard',ylabel='Survival rate',title='Survival by family size');savefig('titanic_family.png')
 # Giữ boong cabin trước khi bỏ thuộc tính thiếu nhiều; điền tuổi theo trung vị nhóm hạng vé/giới tính.
 x=d.drop(columns=['body','boat','home.dest','ticket','age_bin','age_smoothed']).copy(); x['cabin_deck']=x.cabin.astype('string').str[0].fillna('Unknown');x=x.drop(columns='cabin')
 x['age']=x.groupby(['pclass','sex']).age.transform(lambda s:s.fillna(s.median())); x['age']=x.age.fillna(x.age.median());x['embarked']=x.embarked.fillna(x.embarked.mode()[0]);x['fare']=x.fare.fillna(x.fare.median()).astype(int)
 x['title']=x.name.str.extract(r',\s*([^.]*)\.')[0].str.strip().replace({'Mlle':'Miss','Ms':'Miss','Mme':'Mrs'}).fillna('Unknown');x=x.drop(columns='name')
 x['sex_code']=x.sex.map({'male':0,'female':1});x=pd.concat([x,pd.get_dummies(x.embarked,prefix='embarked',dtype=int)],axis=1);x['age']=x.age.round().astype(int)
 x['age_band']=pd.cut(x.age,[0,10,18,22,27,33,40,66,np.inf],labels=False,include_lowest=True)
 x['age_group']=pd.cut(x.age,[-1,10,18,22,27,33,40,66,np.inf],labels=False)
 x['fare_group']=pd.cut(x.fare,[-np.inf,7.91,14.454,31,99,250,np.inf],labels=False,include_lowest=True);x['age_class']=x.age*x.pclass;x['fare_per_person']=x.fare/(x.sibsp+x.parch+1)
 num=x.select_dtypes(include='number').columns; x[[c+'_scaled' for c in num]]=MinMaxScaler().fit_transform(x[num]); print('\nMẫu đã tiền xử lý:\n',x.head().to_string(index=False)); print('Số giá trị thiếu sau xử lý:',int(x.isna().sum().sum()));x.to_csv(OUT/'titanic_clean.csv',index=False)
def bank():
 student(); d=pd.read_csv(DATA/'bank'/'bank-full.csv',sep=';');print('Kích thước:',d.shape);print(d.info());print(d.describe(include='all').T.to_string()); print('Giá trị thiếu theo cột:',d.isna().sum().sort_values(ascending=False).head()); print('Tỷ lệ đăng ký:\n',d.y.value_counts(normalize=True))
 fig,ax=plt.subplots(figsize=(8,4));d.groupby('job').y.apply(lambda s:(s=='yes').mean()).sort_values().plot.barh(ax=ax);ax.set(xlabel='Subscription rate',title='Subscription by occupation');savefig('bank_subscription_by_job.png')
 fig,ax=plt.subplots(figsize=(8,4));pd.crosstab(pd.cut(d.age,[0,25,35,45,55,100]),d.y,normalize='index').plot.bar(stacked=True,ax=ax);ax.set(ylabel='Share',title='Subscription by age group');savefig('bank_subscription_by_age.png')
 print('Không dùng duration để dự đoán trước cuộc gọi vì đây là thông tin rò rỉ từ kết quả.')
 d.to_csv(OUT/'bank_clean.csv',index=False)
def environment():
 student(); f=pd.read_excel(DATA/'tb_tracking.xlsx',header=None); f.columns=['id','device_id','co_level','humidity','temperature','time'];f.time=pd.to_datetime(f.time,errors='coerce');f=f[f.time>=pd.Timestamp('2018-01-03')].copy();f['minutes']=f.time.dt.hour*60+f.time.dt.minute
 print('Số dòng hợp lệ từ 2018-01-03:',len(f));print(f.head().to_string(index=False));f.to_csv(OUT/'tb_tracking_clean.csv',index=False)
 for col in ['co_level','humidity','temperature']:
  fig,ax=plt.subplots(figsize=(7,4));ax.scatter(f.minutes,f[col],s=10,alpha=.6);ax.set(xlabel='Minutes after midnight',ylabel=col,title=f'{col} by time of day');savefig(f'tb_{col}.png')
def retail(country='United Kingdom',sup=.03,conf=.50,prefix='uk'):
 student(); f=pd.read_excel(DATA/'Online Retail.xlsx'); f['Description']=f.Description.astype('string').str.strip();f=f.dropna(subset=['InvoiceNo','Description']);f['InvoiceNo']=f.InvoiceNo.astype(str);f=f[~f.InvoiceNo.str.contains('C',case=False,na=False)];print('Rows:',len(f),'Invoices:',f.InvoiceNo.nunique());print('Số dòng theo quốc gia (10 nước đầu):\n',f.Country.value_counts().head(10))
 d=f[f.Country.eq(country)].copy();d=d.groupby(['InvoiceNo','Description'],as_index=False).Quantity.sum(); d=d.pivot(index='InvoiceNo',columns='Description',values='Quantity').fillna(0);d=d.gt(0);d=d.drop(columns=['POSTAGE'],errors='ignore');print(country,'transactions/items:',d.shape)
 # Apriori và FP-Growth dùng cùng ngưỡng; giới hạn độ dài tập phổ biến để kết quả dễ xem và chạy được trên máy cá nhân.
 minsup_count=max(1,int(np.ceil(sup*len(d)))); print('Support threshold:',sup,'count:',minsup_count)
 a=apriori(d,min_support=sup,use_colnames=True,max_len=3,low_memory=True);g=fpgrowth(d,min_support=sup,use_colnames=True,max_len=3)
 def rules(p):
  if p.empty:return pd.DataFrame(columns=['antecedents','consequents','support','confidence','lift'])
  return association_rules(p,metric='confidence',min_threshold=conf)
 ra,rg=rules(a),rules(g); print('Apriori patterns/rules:',len(a),len(ra));print('FP-growth patterns/rules:',len(g),len(rg));print('So sánh tập phổ biến:',set(map(frozenset,a.itemsets))==set(map(frozenset,g.itemsets)))
 print('\nCác luật Apriori nổi bật:\n',ra.sort_values(['confidence','support'],ascending=False).head(15).to_string(index=False) if len(ra) else 'Không có luật phù hợp.')
 fig,ax=plt.subplots(figsize=(7,5));
 if len(ra): ax.scatter(ra.support,ra.confidence,c=ra.lift,cmap='viridis',s=20);fig.colorbar(ax.collections[0],ax=ax,label='Lift')
 ax.set(xlabel='Support',ylabel='Confidence',title=f'{country}: association rules (Apriori)');savefig(prefix+'_rules_scatter.png')
 a.to_csv(OUT/f'{prefix}_apriori_itemsets.csv',index=False);g.to_csv(OUT/f'{prefix}_fpgrowth_itemsets.csv',index=False);ra.to_csv(OUT/f'{prefix}_apriori_rules.csv',index=False);rg.to_csv(OUT/f'{prefix}_fpgrowth_rules.csv',index=False)
def germany():
 retail('Germany',.05,.50,'germany')
 retail('France',.07,.70,'france')
def groceries():
 student();import csv
 with open(DATA/'groceries.csv',encoding='utf-8-sig',newline='') as fh: baskets=[[v.strip() for v in row if v.strip()] for row in csv.reader(fh)]
 from mlxtend.preprocessing import TransactionEncoder
 enc=TransactionEncoder(); arr=enc.fit(baskets).transform(baskets); d=pd.DataFrame(arr,columns=enc.columns_);print('Transactions/items:',d.shape)
 # Threshold sweep exactly spans the requested range; max_len=3 prevents explosive output at support=1 transaction.
 thresholds=[.0001,.00025,.0005,.00075,.001];rows=[]
 for s in thresholds:
  for algo,fn in [('Apriori',apriori),('FP-Growth',fpgrowth)]:
   t=time.perf_counter(); z=fn(d,min_support=s,use_colnames=True,max_len=3,**({'low_memory':True} if fn is apriori else {}));elapsed=time.perf_counter()-t;rows.append({'algorithm':algo,'min_support':s,'pattern_count':len(z),'seconds':elapsed});print(algo,f'{s:.4%}',len(z),'patterns',f'{elapsed:.2f}s')
 res=pd.DataFrame(rows);res.to_csv(OUT/'groceries_benchmark.csv',index=False)
 fig,ax=plt.subplots(figsize=(7,4));
 for alg,g in res.groupby('algorithm'):ax.plot(g.min_support*100,g.seconds,marker='o',label=alg)
 ax.set(xlabel='Minimum support (%)',ylabel='Runtime (seconds)',title='Apriori vs FP-Growth on Groceries');ax.legend();savefig('groceries_runtime.png')
 print('\nBảng đo thời gian:\n',res.to_string(index=False)); print('Độ dài tập phổ biến tối đa bằng 3 để thời gian và bộ nhớ phù hợp với máy cá nhân.')
def dispatch(name): {'titanic':titanic,'bank':bank,'environment':environment,'uk_retail':retail,'germany':germany,'groceries':groceries}[name]()
