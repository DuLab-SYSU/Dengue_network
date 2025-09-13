
import collections
import matplotlib.pyplot as plt
import networkx as nx
import random
import pandas as pd
import numpy as np
import json
import math
import xlwt

def get_intensity(region_info,g1):
    def gaussian(dist, sigma=10.):
        return math.e**(-dist**2/2/sigma**2)

    nodes=g1.nodes()
    edges=g1.edges(data='weight')

    #所有地区的序列数目
    region_ls=[];randt_items=[]
    for each in nodes:
        region=(region_info[each][0],region_info[each][1][:4])
        region_ls.append(region)
        randt_items.append((region_info[each][0],region_info[each][1][:4]))

    ##统计每个地区总的序列数
    re_dic={}
    for eachr in set(region_ls):
        re_dic[eachr]=region_ls.count(eachr)


    #每个节点的出的节点
    outn={}
    for nn in nodes:
        outn[nn]=[]
        for eache in edges:
            if nn ==eache[0]:
                outn[nn].append(eache[1])

    #每个节点的进的节点
    inn={}
    for nn in nodes:
        inn[nn]=[]
        for eache in edges:
            if nn ==eache[1]:
                inn[nn].append(eache[0])


    #节点地区信息
    placels=[]
    for each in nodes:
        placels.append((region_info[each][0],region_info[each][1][:4]))


    ##统计输出地区的频率,考虑边的权重
    def freq_out(inn,a,b):
        in_freq={}
        for eachp in set(placels):
            ls=[];region_ls=[]
            for k,v in inn.items():
                if (region_info[k][0],region_info[k][1][:4])==eachp:
                    for vv in v:
                        for eache in edges:  #
                            if k == eache[a] and vv == eache[b]:  # 统计输出地
                                weight_value = float(eache[2])
                                weight=gaussian(weight_value)  #距离转换为权重
                                region_ls.append((region_info[vv][0],region_info[vv][1][:4]))
                                ls.append((region_info[vv][0],region_info[vv][1][:4],weight))

            freq_ls=[]
            for pp in set(region_ls):
                all_value=0
                for eachone in ls:
                    if (eachone[0],eachone[1])==pp:
                        value=eachone[2]
                        all_value+=value
                freq_ls.append((pp,all_value))

            in_freq[eachp] = freq_ls

        return in_freq


    #输出
    ls3=freq_out(outn,0,1)

    #输入
    ls2=freq_out(inn,1,0)
    # print(ls2)

###############
    ###输出：把本地部分挑出来
    local={}
    ex_intensity={}
    for k,v in ls3.items():  ##根据输入与输出，更改ls
        intensity=[]
        for each in v:
            if each[0]==k:
                local[k]=each[1]/re_dic[k]
            else:
                intensity.append(each[1])
        ex_intensity[k]=sum(intensity)/re_dic[k]

    #没有本地部分的，其本地强度设为0
    for each in set(placels):
        if each not in local.keys():
            local[each]=0
    print(len(local))
####################

####################
    ###输入：把本地部分挑出来
    local_im = {}
    im_intensity = {}
    for k, v in ls2.items():
        intensity = []
        for each in v:
            if each[0] == k:
                local_im[k] = each[1] / re_dic[k]
            else:
                intensity.append(each[1])  
        im_intensity[k] = sum(intensity) / re_dic[k]

    #没有本地部分的，其本地强度设为0
    for each in set(placels):
        if each not in local_im.keys():
            local_im[each]=0
    print(len(local_im))
####################

    all_intensity={}
    for k, v in local.items():
        all_intensity[k]=[v,ex_intensity[k],im_intensity[k],re_dic[k]]

    return all_intensity

