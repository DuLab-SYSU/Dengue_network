import multiprocessing
import json
import xlwt
from get_sample_all_case import get_nodes
from get_initial_network import initial_net
from get_directed_network import direct
import threading, time
import networkx as nx


with open('d1_for_net_final.fasta','r') as file:
    lineseq=file.readlines()
dic={}
for line in lineseq:
    if '>' in line:
        id=line.split('|')[0].strip()
        region=line.split('|')[2].strip()
        time=line.split('|')[3].strip()
        dic[id]=(region,time)


def get_network(nn,mm):
    for i in range(nn,mm):
        ###1.采集样本
        sample_ls=get_nodes()
        print('Finish getting sample.')


        ###2.根据抽取样本重新选择距离矩阵
        with open('dis_matrix_d1.json','r') as file2:
            lines1=json.load(file2)  #全部的距离矩阵

        lines=[]  #样本距离矩阵
        for each in lines1:
            if each[0] in sample_ls and each[1] in sample_ls:
                lines.append(each)

        print(len(lines))
        print('Finish getting dis_matrix.')

        ###3.创建初始网络
        initial_network=initial_net(sample_ls,lines)

        ###4.确定网络方向
        ##1)将节点的地区与时间信息读到一个字典中
        dic_sample={}
        for k, v in dic.items():
            if k in sample_ls:
                dic_sample[k]=v
        print(len(dic_sample))
        #2)确定网络方向
        directed_net=direct(initial_network,dic_sample,lines)[0]



        # 每次网络结果放到文件夹中
        output_net = '/home/dell4/PycharmProjects/Guangzhou_analysis/220530_sample/decade_network/dengue1/net_files_2/directed_'+str(i)+'_net.gpickle'
        nx.write_gpickle(directed_net, output_net)

        output_initial_net = '/home/dell4/PycharmProjects/Guangzhou_analysis/220530_sample/decade_network/dengue1/net_files_2/initial_' + str(i) + '_net.gpickle'
        nx.write_gpickle(initial_network,output_initial_net)

        print('进行完的次数:',i)

get_network(0,100)

