struct ArithmeticNode {
    int start=0,terms=0,left=-1,right=-1,checked_level=-1;
    bool checked=false;
};
struct NativeDAG {
    std::vector<ArithmeticNode> nodes;
    int root=-1,frontier_peak=0;
};
inline NativeDAG make_dag(int N,int L){
    if(N<1||N>4096||(L!=1&&L!=2&&L!=4&&L!=8&&L!=12))throw std::runtime_error("native DAG requires N1..4096 and L4/8/12");
    NativeDAG dag;
    auto leaf=[&](int start){dag.nodes.push_back({start,1,-1,-1,-1,false});return int(dag.nodes.size())-1;};
    auto merge=[&](int left,int right,bool checked){
        const auto a=dag.nodes.at(left),b=dag.nodes.at(right);
        if(a.start+a.terms!=b.start)throw std::runtime_error("DAG interval adjacency");
        dag.nodes.push_back({a.start,a.terms+b.terms,left,right,checked?1+std::max(a.checked_level,b.checked_level):-1,checked});
        return int(dag.nodes.size())-1;
    };
    auto reduce=[&](std::vector<int> values,bool checked){
        if(values.empty())throw std::runtime_error("empty DAG reduction");
        while(values.size()>1){std::vector<int> next;
            for(size_t i=0;i<values.size();i+=2)next.push_back(i+1<values.size()?merge(values[i],values[i+1],checked):values[i]);
            values=std::move(next);
        }return values[0];
    };
    const int half=L==12?120:128,tile=half*2;
    std::vector<int> tiles;
    for(int start=0;start<N;start+=tile){std::vector<int> halves;
        for(int h=start;h<std::min(start+tile,N);h+=half){std::vector<int> blocks;
            const int end=std::min(h+half,N);
            for(int k=h;k<end;k+=L){std::vector<int> terms;
                for(int j=k;j<std::min(k+L,end);++j)terms.push_back(leaf(j));
                int root=reduce(std::move(terms),false);dag.nodes[root].checked=true;dag.nodes[root].checked_level=0;blocks.push_back(root);
            }halves.push_back(reduce(std::move(blocks),true));
        }tiles.push_back(reduce(std::move(halves),true));
    }
    std::map<int,int> frontier;
    for(int root:tiles){int order=0;
        while(frontier.count(order)){root=merge(frontier.at(order),root,true);frontier.erase(order++);}
        frontier[order]=root;dag.frontier_peak=std::max(dag.frontier_peak,int(frontier.size()));
    }
    std::vector<int> roots;for(auto it=frontier.rbegin();it!=frontier.rend();++it)roots.push_back(it->second);
    dag.root=roots[0];for(size_t i=1;i<roots.size();++i)dag.root=merge(dag.root,roots[i],true);
    if(dag.nodes[dag.root].start!=0||dag.nodes[dag.root].terms!=N||dag.nodes.size()!=size_t(2*N-1))throw std::runtime_error("DAG full coverage");
    return dag;
}
inline std::map<std::pair<int,int>,Geometry> geometry(const NativeDAG&dag,int first){
    std::map<std::pair<int,int>,Geometry> out;
    for(const auto&n:dag.nodes)if(n.checked){
        Geometry g;g.node={first,n.start,n.terms,n.checked_level};
        if(n.left>=0&&dag.nodes[n.left].checked){
            const auto&a=dag.nodes[n.left];const auto&b=dag.nodes[n.right];
            if(!b.checked)throw std::runtime_error("mixed checked/unobserved children");
            g.children={node_id({first,a.start,a.terms,a.checked_level}),node_id({first,b.start,b.terms,b.checked_level})};
            out.at({a.start,a.terms}).parent=node_id(g.node);out.at({b.start,b.terms}).parent=node_id(g.node);
        }out[{n.start,n.terms}]=std::move(g);
    }return out;
}
