import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy.stats import spearmanr
from sklearn import preprocessing
import seaborn as sns

data=pd.read_csv('final_1990-1999.csv')
cls=data.columns.tolist()
print(cls)
ls=['local_intensity', 'ex_intensity', 'im_intensity', 'tip_freq',
    'betweenness_centrality']

mean_dic={}
for each in ls:
    sta=data[each]
    meanum=np.mean(sta)
    mean_dic[each]=meanum
print(mean_dic)
data['label']=''
data['role']=''


for index,row in data.iterrows():
    local=data['local_intensity'][index]
    region=data['Unnamed: 0'][index]
    exinten=data['ex_intensity'][index]
    iminten=data['im_intensity'][index]
    be=data['betweenness_centrality'][index]
    tip=data['tip_freq'][index]
    if local > mean_dic['local_intensity'] and exinten > mean_dic['ex_intensity'] and iminten < mean_dic['im_intensity']:
        data['label'][index]='origin'
        data['role'][index]=1



    elif be > mean_dic['betweenness_centrality'] and exinten > mean_dic['ex_intensity'] and iminten > mean_dic['im_intensity']:
        data['label'][index] = 'hub'
        data['role'][index] = 2



    elif tip > mean_dic['tip_freq'] and exinten < mean_dic['ex_intensity'] and  iminten > mean_dic['im_intensity']:
        data['label'][index] = 'destination'
        data['role'][index] = 3
    else:
        data['role'][index] = 0


data=data.fillna('a')
for index,row in data.iterrows():
    lsn=list(row)
    if 'a' in lsn:
        data.drop(index,axis=0,inplace=True)



print(data)
data.to_csv('d1_role_1999.csv')

