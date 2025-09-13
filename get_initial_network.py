

import networkx as nx
import json


def initial_net(sample_ls,lines):   #nodes_ls是节点列表，lines是距离列表

    G = nx.Graph()
    G.add_nodes_from(sample_ls)  # sample_ls是一个列表
    dic = {}
    for each in sample_ls:
        values = []
        for line in lines:
            key = line[0].strip()  #
            key2 = line[1].strip()
            if key == each or key2 == each:
                values.append(float(line[2]))
        dic[each] = min(values)

    # 10%分布的界值
    values_ls = []
    for v in dic.values():
        values_ls.append(v)

    values_ls = sorted(values_ls)  # 从小到大的排序
    ls_value10 = values_ls[int(len(values_ls) * 0.99)]  
    print('cutoff', ls_value10, values_ls.index(ls_value10), sep=':')

    # 在图节点上，按条件连边
    for k in lines:
        v = float(k[2])
        link = (k[0], k[1], v)
        if v < ls_value10:
            G.add_weighted_edges_from([link])  # 连边，且加上边的权重

    print('顶点数', nx.number_of_nodes(G))  # 输出图的顶点数
    print('边数', nx.number_of_edges(G))  # 输出图的边数
    print('连通子图数量', nx.number_connected_components(G))  # 输出图的连通子图数量

    output_file = 'initial_net.gpickle'
    nx.write_gpickle(G, output_file)

    print('Finish initial network')

    return G






