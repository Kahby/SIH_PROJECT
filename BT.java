import java.util.*;
public class BT {
    static class Node{
        int data;
        Node left;
        Node right;
        Node(int data){
            this.data=data;
            this.left=null;
            this.right=null;
        }
    }
    static class BinaryTree{
        static int idx=-1;   // static int i jagah agar sirf int use kare toh koi dikkat?? kya yeh BInary tree class ke andar buildtree jo obj hai woh 
        public static Node buildTree(int nodes[]){
            idx++;
            if(nodes[idx]==-1){
                return null; 
            }
            Node newNode=new Node(nodes[idx]);
            newNode.left=buildTree(nodes);
            newNode.right=buildTree(nodes);
            return newNode;
        }
        public static void preorder(Node root){
            if(root==null){
                return;
            }
            System.out.print(root.data+" ");
            preorder(root.left);
            preorder(root.right);

        }
        public static void inorder(Node root){
            if(root==null){
                return;
            }
            inorder(root.left);
            System.out.print(root.data+" ");
            inorder(root.right);
        }
        public static void postorder(Node root){
            if(root==null){
                return;
            }
            postorder(root.left);
            postorder(root.right);
            System.out.print(root.data+" ");
        }
        public static void lvlorder(Node root){
            Queue<Node> q=new LinkedList<>();
            q.add(root);
            q.add(null);
            while(!q.isEmpty()){
                Node currNode=q.remove();
                if(currNode==null){
                    System.out.println();
                    if(q.isEmpty()){
                        break;
                    }
                    else{
                        q.add(null);
                    }
                }
                else{
                    System.out.print(currNode.data+" ");
                    if(currNode.left!=null){
                        q.add(currNode.left);
                    }
                    if(currNode.right!=null){
                        q.add(currNode.right);
                    }
                }
            }
        }
        public static int Sum(Node root){
            if(root==null){
                return 0;
            }
            int left =Sum(root.left);
            int right=Sum(root.right);
            return left+right+root.data;
        }
        public static int maxh(Node root){
            if(root==null){
                return 0;
            }
            int lh=maxh(root.left);
            int rh=maxh(root.right);
            return Math.max(lh, rh)+1;
        }
        public static int DiameterTree(Node root){
            if(root==null){
                return 0;
            }
            int lh=maxh(root.left);
            int ld=DiameterTree(root.left);
            int rh=maxh(root.right);
            int rd=DiameterTree(root.right);
            return Math.max((lh+rh+1),Math.max(ld,rd));
        }
        public static class Info{
            int diam;
            int ht;
            Info(int diam,int ht){
                this.diam=diam;
                this.ht=ht;
            }
        }
        public static Info diameter(Node root){
            if(root==null){
                return new Info(0,0);
            }
            Info Left=diameter(root.left);
            Info Right=diameter(root.right);
            int diam=Math.max(Math.max(Left.diam,Right.diam),(Left.ht+Right.ht+1));
            int ht=Math.max(Left.ht,Right.ht)+1;
            return new Info(diam,ht);
        }
        public static boolean IsIdentical(Node root,Node subtree){
            if(root==null && subtree==null){
                return true;
            }
            if(root==null||subtree==null||root.data!=subtree.data){
                return false;
            }
            if(!IsIdentical(root.left,subtree.left)){
                return false;
            }
            if(!IsIdentical(root.right,subtree.right)){
                return false;
            }
            return true;
        }
        public static boolean IsSubtree(Node root,Node subtree){
            if(root==null){
                return false;
            }
            if(root.data==subtree.data){
                if(IsIdentical(root,subtree)){
                    return true;
                }
            }
            boolean left=IsSubtree(root.left,subtree);
            boolean right=IsSubtree(root.right,subtree);
            return left||right;
        }
        public static class Inf{
            Node node;
            int hd;
            public Inf(Node node,int hd){
                this.node=node;
                this.hd=hd;
            }
        }
        public static void topview(Node root){
            Queue<Inf> q=new LinkedList<>();
            HashMap<Integer,Node> map=new HashMap<>();
            q.add(new Inf(root,0));
            q.add(null);
            int min=0;
            int max=0;
            while(!q.isEmpty()){
                Inf curr=q.remove();
                if(curr==null){
                    if(q.isEmpty()){
                        break;
                    }
                    else{
                        q.add(null);
                    }
                }
                else{
                    if(!map.containsKey(curr.hd)){
                        map.put(curr.hd,curr.node);
                    }
                    if(curr.node.left!=null){
                        q.add(new Inf(curr.node.left,curr.hd-1));
                        min=Math.min(min,curr.hd-1);
                    }
                    if(curr.node.right!=null){
                        q.add(new Inf(curr.node.right,curr.hd+1));
                        max=Math.max(max,curr.hd+1);
                    }
                }
            }
            for(int i=min;i<=max;i++){
                System.out.print(map.get(i).data);
            }
    
        }
        // public static boolean getPath(Node root,int n1,ArrayList<Node> path){
        //     if(root==null){
        //         return false;
        //     }
        //     if(root.data==n1){
        //         return true;
        //     }
        //     path.add(root);
        //     boolean foundLeft=getPath(root.left,n1,path);
        //     boolean foundRight=getPath(root.right,n1,path);
        //     if(foundLeft||foundRight){
        //         return true;
        //     }
        //     path.remove(path.size()-1);
        //     return false;
        // }
        // public static Node lca(Node root,int n1,int n2){
        //     ArrayList<Node> path1=new ArrayList<>();
        //     ArrayList<Node> path2=new ArrayList<>();
        //     getPath(root,n1,path1);
        //     getPath(root,n2,path2);
        //     int i=0;
        //     for(;i<path1.size() && i<path2.size();i++){
        //         if(path1.get(i)!=path2.get(i)){
        //             break;
        //         }
        //     }
        //     return path1.get(i-1); 

        // }
        public static boolean getPath(Node root,int n,ArrayList<Node> path){
            if(root==null){
                return false;
            }
            if(root.data==n){
                return true;
            }
            path.add(root);
            boolean foundLeft=getPath(root.left,n,path);
            boolean foundRight=getPath(root.right,n,path);
            if(foundLeft||foundRight){
                return true;
            }
            path.remove(path.size()-1);
            return false;
        }
        public static Node lca(Node root,int n1,int n2){
            ArrayList<Node> path1=new ArrayList<>();
            ArrayList<Node> path2=new ArrayList<>();

            getPath(root,n1,path1);
            getPath(root,n2,path2);
            int i=0;
            for(;i<path1.size() && i<path2.size();i++){
                if(path1.get(i)!=path2.get(i)){
                    break;
                }
            }
            return path1.get(i-1);
        }
        public static Node lca2(Node root,int n1,int n2){
            if(root==null||root.data==n1||root.data==n2){
                return root;
            }
            Node LeftLca=lca2(root.left,n1,n2);
            Node RightLca=lca2(root.right,n1,n2);
            if(RightLca==null){
                return LeftLca;
            }
            if(LeftLca==null){
                return RightLca;
            }
            return root;
        }
        public static int getDist(Node root,int n){
            if(root==null){
                return -1;
            }
            if(root.data==n){
                return 0;
            }
            int Leftdist=getDist(root.left,n);
            int Rightdist=getDist(root.right, n);
            if(Leftdist==-1 && Rightdist==-1){
                return -1;
            }
            else if(Rightdist==-1){
                return Leftdist+1;
            }
            else{
                return Rightdist+1;
            }
        }

        public static int minDist(Node root,int n1,int n2){
            Node lca=lca2(root, n1, n2);
            int dist1=getDist(lca,n1);
            int dist2=getDist(lca,n2);
            return (dist1+dist2);
            
        }
        public static int KAncestor(Node root,int n,int k){
            if(root==null){
                return -1;
            }
            if(root.data==n){
                return 0;
            }
            int Left=KAncestor(root.left, n, k);
            int Right=KAncestor(root.right, n, k);
            if(Left==-1 && Right==-1){
                return -1;
            }
            int max=Math.max(Left,Right);
            if(max+1==k){
                System.out.print(root.data);
            }
            return max+1;
        }
        public static int tts(Node root){
            if(root==null){
                return 0;
            }
            int left=tts(root.left);
            int right=tts(root.right);
            int data=root.data;
            int newleft=root.left==null?0:root.left.data;
            int newright=root.right==null?0:root.right.data;
            root.data=left+newleft+right+newright;
            return data;
        }
    }
    
    public static void main(String args[]){
        Node root=new Node(1);
        root.left=new Node(2);
        root.left.left=new Node(4);
        root.left.right=new Node(5);
        root.right=new Node(3);
        root.right.left=new Node(6);
        root.right.right=new Node(7);
        Node subroot=new Node(2);
        subroot.left=new Node(4);
        subroot.right=new Node(5);
        BinaryTree.tts(root);
        BinaryTree.preorder(root);

    }
}


// (1)  <-- The main entrance
// /   \
// (2)   (3) <-- Rooms
// /  \   /  \
// (4)  (5)(6)  (7) <-- More rooms