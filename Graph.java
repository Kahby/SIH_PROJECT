import java.util.*;
import java.util.LinkedList;
public class Graph{
    static class Edge{
        int src;
        int dest;
        int wt;
        public Edge(int s,int d,int w){
            this.src=s;
            this.dest=d;
            this.wt=w;
        }
    }
    public static void bfs(ArrayList<Edge>graph[],int V){
        Queue<Integer>q=new java.util.LinkedList<>();
        boolean vis[]=new boolean[V];
        q.add(0);
        while(!q.isEmpty()){
            int curr=q.remove();
            if(!vis[curr]){
                System.out.print(curr +" ");
                vis[curr]=true;
                for(int i=0;i<graph[curr].size();i++){
                    q.add(graph[curr].get(i).dest);
                }
            }
        }
    }
    public static void dfs(ArrayList<Edge>[] graph,int curr,boolean[]vis){
        vis[curr]=true;
        System.out.print(curr +" ");
        for(int i=0;i<graph[curr].size();i++){
            Edge e=graph[curr].get(i);
            if(!vis[curr]){
                dfs(graph,e.dest,vis);
            }
        }
    }
    public static boolean hasPath(ArrayList<Edge>[] graph,int src,int dest,boolean vis[]){
        if(src==dest){
            return true;
        }
        vis[src]=true;
        for(int i=0;i<graph[src].size();i++){
            Edge e=graph[src].get(i);
            if(!vis[e.dest]&&hasPath(graph,e.dest,dest,vis)){
                return true;
            }
        }
        return false;
    }
    public static void calIndeg(ArrayList<Edge> graph[],int indeg[]){
        for(int i=0;i<graph.length;i++){
            for(int j=0;j<graph[i].size();j++){
                Edge e=graph[i].get(j);
                indeg[e.dest]++;
            }
        }
    }
    public static void topSort(ArrayList<Edge> graph[]){
        int indeg[]=new int[graph.length];
        Queue<Integer>q=new LinkedList<>();
        for(int i=0;i<indeg.length;i++){
            if(indeg[i]==0){
                q.add(i);
            }
        }
        while(!q.isEmpty()){
            int curr=q.remove();
            System.out.print(curr+" ");
            for(int i=0;i<graph[curr].size();i++){
                Edge e=graph[curr].get(i);
                indeg[e.dest]--;
                if(indeg[e.dest]==0){
                    q.add(e.dest);
                }
            }
        }
        System.out.println();
    }
    public static void printAllpath(ArrayList<Edge> graph[],int start,int dest,String path){
        if(start==dest){
            System.out.println(path+dest);
            return;
        }
        for(int i=0;i<graph[start].size();i++){
            Edge e=graph[start].get(i);
            printAllpath(graph, e.dest, dest, path+start);
        }
    }
    public static void main(String args[]){
        int V=6;
        ArrayList<Edge>graph[]=new ArrayList[V];
        for(int i=0;i<V;i++){
            graph[i]=new ArrayList<>();
        }
        graph[0].add(new Edge(0,3,1));
        graph[2].add(new Edge(2,3,1));

        graph[3].add(new Edge(3,1,1));
        graph[4].add(new Edge(4,0,1));
        graph[4].add(new Edge(4,1,1));
        graph[5].add(new Edge(5,0,1));
        graph[5].add(new Edge(5,2,1));
        // for(int i=0;i<graph[2].size();i++){
        //     System.out.println(graph[2].get(i).dest);
        // }
        // System.out.print(hasPath(graph, 0, 4,new boolean[V]));
        // topSort(graph);
        printAllpath(graph, 5, 1, "");
    }
}