import pandas as pd
import json
import random
import math

def get_nodes():

    ##每地每年的case
    all_case_dic={};all_place=[]
    case_data=pd.read_excel('120_regions_case_corrected.xls')
    case_data=case_data.fillna(0)  #用0填充空值

    ##替换地名
    case_data.replace('Brunei Darussalam' , 'Brunei' , inplace = True)
    case_data.replace('Republic of Korea' , 'South Korea' , inplace = True)
    case_data.replace("Lao People's Democratic Republic" , 'Laos' , inplace = True)
    case_data.replace('Timor-Leste' , 'East Timor' , inplace = True)

    for index, row in case_data.iterrows():
        place=str(case_data['Region'][index]).strip()
        time=str(case_data['Year'][index])
        case=float(case_data['Case'][index])
        all_case_dic[(place,time)]=case
        all_place.append(place)

    ###有病例的地区列表
    region_ls=list(set(all_place))

    ##用1990-2018年的均值填充2019年的结果
    for eachr in region_ls:
        ls=[]
        for k, v in all_case_dic.items():
            if k[0]==eachr:
                ls.append(v)
        all_case_dic[(eachr,'2019')]=sum(ls)/len(ls)


    ##每年有序列的地区，组成一个字典
    dic={};year_ls=[]
    with open('d1_distribution.txt', 'r') as f3:
        lines=f3.readlines()[1:]
    for line in lines:
        key=(line.split('\t')[0],line.split('\t')[1])
        year_ls.append(line.split('\t')[1])
        dic[key]=line.split('\t')[2].replace('\n','')


    year_dic={}
    for eachy in set(year_ls):
        re_ls=[]
        for k, v in dic.items():
            if k[1]==eachy:
                re_ls.append(k[0])
        year_dic[eachy]=re_ls


    ##计算纳入按比例采样的地区，每年病例总数与序列总数
    case_dic={};seq_dic={}
    for i in range(30):  #1990-2019年，2018或2019年以前面的2017或2018年的病例数据填充
        year=str(1990+i)
        num_case=[];num_seq=[]
        if year in set(year_ls):
            for each in year_dic[year]:
                if each in region_ls:
                    value= all_case_dic[(each,year)]   #读取case字典
                    num_case.append(value)
                    num_seq.append(int(dic[(each,year)])) #每地每年的序列数

            case_dic[year] = sum(num_case)  # 各地每年的病例数加和
            seq_dic[year]=sum(num_seq)  #各地每年的序列数加和


    ###按比例采样
    ex_seq_dic={}
    for i in range(30):
        year=str(1990+i)  #1990-2019年，2018或2019年以前面的2017或2018年的病例数据填充
        if year in set(year_ls):  # 有这个年份的数据才算进去
            for each in year_dic[year]:
                if each in region_ls:
                    value = all_case_dic[(each, year)]  # 读取case字典
                    num_seq=(value/case_dic[year])*(int(seq_dic[year]))   ##按比例采集序列的期望值
                    ex_seq_dic[(each,year)] = math.ceil(num_seq)  #取整



    ##最终按比例采样的字典  （与期望值比较，比期望值大的，按照期望值取，小的则按照现有的序列数取）
    final_dic={}
    for k, v in ex_seq_dic.items():
        if v > int(dic[k]):
            final_dic[k]=int(dic[k])
        else:
            final_dic[k]=v


    fillks=[]
    for each in dic.keys():
        if each not in final_dic.keys():
            fillks.append(each)


    #填补
    for eachk in fillks:
        if int(eachk[1]) < 1990:
            final_dic[eachk]=dic[eachk]    #1990年以前的按照原有序列取
        else:
            final_dic[eachk]=dic[eachk]   #没有病例数据的，则按原有的序列取


    ###读取序列
    with open('d1_for_net_final.fasta','r') as file1:
        lines=file1.readlines()

    dic={}
    year_ls=[]
    region_ls=[]
    for line in lines:
        if '>' in line:
            id=line.split('|')[0].strip()
            year=line.split('|')[3].strip()[:4]
            region=line.split('|')[2].strip()
            dic[id]=(region,year)
            year_ls.append(year)
            region_ls.append(region)
    year_set=set(year_ls)
    region_set=set(region_ls)


    ##每个地区，每年的序列单独列为一个列表，存在字典中
    nodes_dic={}
    count=0
    for eachr in region_set:
        for eachy in year_set:
            if int(eachy)<=2009:
                ls=[]
                for k,v in dic.items():
                    if v[0]==eachr and v[1]==eachy:
                        ls.append(k)
                if len(ls)>0:
                    nodes_dic[(eachr,eachy)]=ls  # 每个地区，每年的序列单独列为一个列表，存在字典中
                    count+=(len(ls))  #检查总数是否一致


    ###按需要值抽样
    sample_ls=[]    ##最终采集到的样本
    for k,v in nodes_dic.items():
        target=random.sample(v,int(final_dic[k]))
        sample_ls.extend(target)

    # print(sample_ls)
    print('最终采集到的样本总数',len(sample_ls))

    return  sample_ls


get_nodes()