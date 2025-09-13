from imblearn.over_sampling import SMOTE
from collections import Counter
from sklearn.datasets import make_classification
from imblearn.over_sampling import BorderlineSMOTE
import  pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.ensemble import *
from  sklearn.model_selection import train_test_split
from sklearn import datasets, linear_model
from sklearn.metrics import mean_squared_error, r2_score, mean_absolute_error,explained_variance_score
from sklearn.linear_model import Ridge
from sklearn.linear_model import Lasso
from sklearn.linear_model import *
from sklearn import svm
from sklearn import tree
from sklearn import neighbors
from xgboost import XGBClassifier
from sklearn import preprocessing
from lightgbm import LGBMClassifier
from sklearn import metrics  # 分类结果评价函数
import shap
import pickle
from xgboost import plot_importance
import matplotlib.pyplot as plt

result_data=pd.DataFrame(index=['xgboost','random forest','LGBM'],columns=['accuracy','recall','f1'])



##读出数据文件
data=pd.read_csv('d2_samples.csv')
##特征数据归一化处理
data= data.iloc[:,13:]
cls=data.columns.tolist()


###数据归一化（最大最小标准化（Min-Max Normalization）:这个过程使得特征的范围在[0,1]内。首先计算每个数值特征的最小值个最大值，然后对特征的每个值均进行以下变换
min_max_normalizer=preprocessing.MinMaxScaler(feature_range=(0,1))
scaled_data=min_max_normalizer.fit_transform(data)
data_normalized=pd.DataFrame(scaled_data,columns=cls)
data=data_normalized

#
xx=['Forest area', 'GDP per capita', 'Urban population growth',
   'Physicians', 'Population density', 'Urban population', 'Rural population', 'External air passenger flow', 'Internal air passenger flow', 'Cases exported by air', 'Cases imported by air',
    'Intra-regional cases by air',
   'School enrollment', 'mean temperature','diurnal temperature range','cloud cover','ground forst frequency','potential evapotranspiration',
    'rain days','precipitation','relative humidity']


print(data)

##读取分类标签
y_RAW=data['destination']


# 特征矩阵
x_feature=data.iloc[:,:-3]
print(x_feature)
print(x_feature.shape)

xls=[]
for index, row in data.iterrows():
    ls = []
    for each in xx:
        ls.append(data[each][index])
    xls.append(ls)


##全部特征
x_RAW=np.array(xls)
# print(x_RAW)

print(x_RAW.shape)
print(y_RAW.shape)

##切分训练集与测试集
train_x,test_x,train_y,test_y = train_test_split(x_RAW,y_RAW,test_size = 0.3,random_state =42)


#####过采样，使数据均衡
print('Original dataset shape %s' % Counter(train_y))
sm = BorderlineSMOTE(random_state=42,kind='borderline-1',k_neighbors=2)
# sm = SMOTE(random_state=42,sampling_strategy='all')
##只针对训练集进行过采样
x_res, y_res = sm.fit_resample(train_x, train_y)
print('Resampled dataset shape %s' % Counter(y_res))
print(x_res.shape)
print(y_res.shape)

#####xgboost#####
model = XGBClassifier() # 实例化模型XGBClassifier()   #scale_pos_weight=10
model=model.fit(x_res, y_res)  # 在训练集上训练模型
with open('des_xgboost_model','wb')as f: #python路径要用反斜杠
    pickle.dump(model,f) #将模型dump进f里面
# print(model)  # 输出模型XGBClassifier()

# 在测试集上测试模型
expected = test_y # 测试样本的期望输出
predicted = model.predict(test_x)  # 测试样本预测

# 输出结果
report=metrics.classification_report(expected, predicted)
print(metrics.classification_report(expected, predicted))  # 输出结果，精确度、召回率、f-1分数
print(type(report))

print(metrics.confusion_matrix(expected, predicted))  # 混淆矩阵
# auc = metrics.roc_auc_score(test_y, predicted)
# print('AUC',auc)
accuracy = metrics.accuracy_score(test_y, predicted)  # 求精度
recall=metrics.recall_score(test_y, predicted)
f1=metrics.f1_score(test_y, predicted)
print("xgboost,Accuracy: %.2f%%" % (accuracy * 100.0))
print("xgboost,recall: %.2f%%" % (recall * 100.0))
print("xgboost,f1: %.2f%%" % (f1 * 100.0))
result_data['accuracy']['xgboost']=accuracy
result_data['recall']['xgboost']=recall
result_data['f1']['xgboost']=f1


##############random forest
rlf = RandomForestClassifier(max_depth=2, random_state=0)
rlf.fit(x_res,y_res)
with open('des_rf_model','wb')as f: #python路径要用反斜杠
    pickle.dump(rlf,f) #将模型dump进f里面
predicted_r = rlf.predict(test_x)  # 测试样本预测
# 输出结果
print(metrics.classification_report(test_y, predicted_r))  # 输出结果，精确度、召回率、f-1分数
accuracy = metrics.accuracy_score(test_y, predicted_r)  # 求精度
recall=metrics.recall_score(test_y, predicted_r)
f1=metrics.f1_score(test_y, predicted_r)
print("random forest,Accuracy: %.2f%%" % (accuracy * 100.0))
print("random forest,recall: %.2f%%" % (recall * 100.0))
print("random forest,f1: %.2f%%" % (f1 * 100.0))
result_data['accuracy']['random forest']=accuracy
result_data['recall']['random forest']=recall
result_data['f1']['random forest']=f1


####计算random forest的shap值
# 引用package并且获得解释器
explainer = shap.TreeExplainer(rlf)
# print(explainer)
# 获取训练集data各个样本各个特征的SHAP值
shap_values = explainer.shap_values(test_x)  #原因待找。难道是因为这是一个多分类的问题？在此处的二分类，可正常运行，所以可能是多分类的原因造成的
# print(type(shap_values[1]))
rfdata=pd.DataFrame(shap_values[1],columns=xx)
rfdata.to_csv('des_rf_shap.csv')

# 模型的基线值ybase就是训练集的目标变量的拟合值的均值
y_base = explainer.expected_value
print(y_base)
# print(shap_values)
# summarize the effects of all the features
shap.summary_plot(shap_values[1], test_x,feature_names=xx, title=plt.title("Destination of DENV-2 (Random Forest)"+'\n',Fontsize=16),max_display=21,plot_size=(4,8),show=False)
plt.savefig('destination_rf',bbox_inches = 'tight',dpi=300)
plt.close()


####计算XGBoost的shap值
# 引用package并且获得解释器
explainer = shap.TreeExplainer(model)
# print(explainer)
# 获取训练集data各个样本各个特征的SHAP值
shap_values = explainer.shap_values(test_x)  #原因待找。难道是因为这是一个多分类的问题？在此处的二分类，可正常运行，所以可能是多分类的原因造成的

xgbdata=pd.DataFrame(shap_values,columns=xx)
xgbdata.to_csv('des_xgb_shap.csv')

# summarize the effects of all the features
shap.summary_plot(shap_values, test_x,feature_names=xx,title=plt.title("Destination of DENV-2 (XGBoost)"+'\n',Fontsize=16),max_display=21,plot_size=(4,8),show=False)
plt.savefig('destination_xgb',bbox_inches = 'tight',dpi=300)
plt.close()

#train the model
lgbm = LGBMClassifier()
lgbm=lgbm.fit(x_res, y_res)
with open('des_lgbm_model','wb')as f: #python路径要用反斜杠
    pickle.dump(lgbm,f) #将模型dump进f里面
print(lgbm)
predicted_l = lgbm.predict(test_x)  # 测试样本预测
print(metrics.classification_report(test_y, predicted_l))  # 输出结果，精确度、召回率、f-1分数
accuracy = metrics.accuracy_score(test_y, predicted_l)  # 求精度
recall=metrics.recall_score(test_y, predicted_l)
f1=metrics.f1_score(test_y, predicted_l)
print("LGBM,Accuracy: %.2f%%" % (accuracy * 100.0))
print("LGBM,recall: %.2f%%" % (recall * 100.0))
print("LGBM,f1: %.2f%%" % (f1 * 100.0))
result_data['accuracy']['LGBM']=accuracy
result_data['recall']['LGBM']=recall
result_data['f1']['LGBM']=f1

####计算LGBM的shap值
# 引用package并且获得解释器
explainer = shap.TreeExplainer(lgbm)
# print(explainer)
# 获取训练集data各个样本各个特征的SHAP值
# print(x_feature)
shap_values = explainer.shap_values(test_x)  #原因待找。全部特征放进去有问题
lgbmdata=pd.DataFrame(shap_values[1],columns=xx)
lgbmdata.to_csv('des_lgbm_shap.csv')

# summarize the effects of all the features
shap.summary_plot(shap_values[1], test_x,feature_names=xx,title=plt.title("Destination of DENV-2 (LGBM)"+'\n',Fontsize=16),max_display=21,plot_size=(4,8),show=False)
plt.savefig('destination_lgbm',bbox_inches = 'tight',dpi=300)
plt.close()

result_data.to_csv("destination_model_result.csv")