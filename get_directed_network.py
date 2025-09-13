
import json
import networkx as nx
import math
import random



def direct(g1,nodes_dic,lines):  #初始网络，时空信息，距离信息

    edges=g1.edges()
    print(len(edges))

    ##读取子片段
    subnets_ls = {};all_els= {};num_edges=[];count=0
    for sub in nx.connected_components(g1):
        if len(list(sub)) > 1:
            subnets_ls[count]=list(sub)
            count+=1
        els=[]
        for each in edges:
            if each[0] in sub and each[1] in sub:
                els.append(each)
                num_edges.append(each)
        all_els[count]=els

    print('Number of subnets included', len(subnets_ls))
    print(len(all_els))
    print(len(num_edges))

    #每个节点的时间定为一个字典
    dic_year = {}
    for k,v in nodes_dic.items():
        k=k.strip() ###去掉空格
        year=v[1][:4]
        dic_year[k]=float(year)

    #每两个节点的距离定为一个字典
    Matrix_Dict={}
    for line in lines:
        k=(line[0],line[1])
        Matrix_Dict[k] = float(line[2])
        k1 = (line[1], line[0])  #反方向的两两节点距离也添加到字典中
        Matrix_Dict[k1] = float(line[2])


    ##确定根节点
    root_ls=sorted(dic_year.items(), key = lambda kv:(kv[1], kv[0]))  #按值排序，找时间最早的根
    root = root_ls[0][0]


    ##所有节点到根节点的距离另存为一个字典
    Matrix_Dict_root={}
    for k, v in Matrix_Dict.items():
        if root == k[0]:
            Matrix_Dict_root[k]=v
        if root==k[1]:
            Matrix_Dict_root[(root,k[0])]=v

    Matrix_Dict_root[(root, root)]=0
    print(len(Matrix_Dict_root))



    ##每个节点到根节点的最短距离
    length_to_root={}
    for k,v in subnets_ls.items():
        if root in v:
            for i in v:
                if i != root:
                    path = nx.dijkstra_path_length(g1, source=root, target=i, weight='weight')  #和上面的计算方式是等价的
                    length_to_root[i] = path
                else:
                    length_to_root[i]=0
        else:
            for i in v:
                length_to_root[i] = 0

    print(len(length_to_root))


    ##添加有方向的边
    direct_edge_lst = []
    for i in num_edges:
        a=sorted(i, key=lambda x: (dic_year[x],length_to_root[x], Matrix_Dict_root[(root,x)] )) + [Matrix_Dict[i]]
        direct_edge_lst.append(tuple(a))  #sorted默认按升序排序

    G = nx.DiGraph()
    G.add_weighted_edges_from(direct_edge_lst)


    try:
        nx.find_cycle(G)
        print('Cycles !!!')
        while nx.find_cycle(G):
            c = nx.find_cycle(G)
            print(c)
            G.remove_edge(c[-1][0], c[-1][1])
            G.add_edge(c[-1][1], c[-1][0], weight=Matrix_Dict[c])
            try:
                nx.find_cycle(G)
                G.remove_edge(c[-1][1], c[-1][0])
                pass
            except:
                break
    except:
        print('No cycle')
        pass
    print('Network Info:')
    print(G.number_of_nodes())
    print(G.number_of_edges())



    print('Finish directing network')

    return G,direct_edge_lst   ##确定好方向的网络，确定好方向的边
