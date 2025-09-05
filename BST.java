import java.util.ArrayList;
public class BST {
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
    public static Node Build(Node root,int val){
        if(root==null){
            root=new Node(val);
            return root;
        }
        if(root.data>val){
            root.left=Build(root.left,val);
            // return root.left; galti kiya tha yaad rakho aage na karo
        }
        else{
            root.right=Build(root.right,val);
            // return root.right;
        }
        return root;

    }
    public static boolean search(Node root,int key){
        if(root==null){
            return false;
        }
        if(root.data==key){
            return true;
        }
        if(root.data>key){
            return search(root.left,key);
        }
        else{
            return search(root.right,key);
        }

    }
    public static void inorder(Node root){
        if(root==null){
            return;
        }
        inorder(root.left);
        System.out.print(root.data+" ");
        inorder(root.right);
    }
    public static Node InorderSuccessor(Node root){
        while(root.left!=null){
            root=root.left;
        }
        return root;
    }
    public static Node delete(Node root,int val){
        if(root.data>val){
            root.left=delete(root.left,val);//dubaraa galri kiya return kardiay tah
        }
        else if(root.data<val){
            root.right=delete(root.right,val);
        }
        else{
            if(root.left==null&&root.right==null){
                return null;
            }
            if(root.left==null){
                return root.right;
            }
            if(root.right==null){
                return root.left;
            }
            Node IS=InorderSuccessor(root.right);
            root.data=IS.data;
            root.right=delete(root,IS.data);

        }
        return root;
    }
    public static void printInRange(Node root,int k1,int k2){
        if(root==null){
            return;
        }
        if(root.data>=k1 && root.data<=k2){
            printInRange(root.left, k1, k2);
            System.out.print(root.data+" ");
            printInRange(root.right, k1, k2);
        }
        else if(root.data<k1){
            printInRange(root.right,k1,k2);
        }
        else{
            printInRange(root.left, k1, k2);
        }
    }
    public static void RTL(Node root,ArrayList<Integer> list){
        if(root==null){
            return;
        }
        list.add(root.data);
        RTL(root.left,list);
        if(root.left==null && root.right==null){
            PrintList(list);
            list.remove(list.size()-1);
            return;
        }
        RTL(root.right,list);
    }
    public static void PrintList(ArrayList<Integer> list){
        for(int i=0;i<list.size();i++){
            System.out.print(list.get(i)+" ");
        }
        System.out.println();
    }
    public static Boolean IsValidBST(Node root,Node min,Node max){ // isko inorder se bhi kar sakte hain
        if(root==null){
            return true;
        }
        if(min!=null && root.data<=min.data){
            return false;
        }
        if(max!=null && root.data>=max.data){
            return false;
        }
        return IsValidBST(root.left,min,root) && IsValidBST(root.right,root,max);
    }
    public static void Mirror(Node root){

    }
    public static Node CreateBST(int arr[],int si,int ei){
        if(si>ei){
            return null;
        }
        int mid=(si+ei)/2;
        Node root=new Node(arr[mid]);
        root.left=CreateBST(arr,si,mid-1);
        root.right=CreateBST(arr,mid+1,ei);
        return root;

    }
    public static void getInorder(Node root,ArrayList<Integer> list){
        if(root==null){
            return;
        }
        getInorder(root.left,list);
        list.add(root.data);
        getInorder(root.right,list);
    }
    public static Node BalancedBST(Node root){
        ArrayList<Integer> list=new ArrayList<>();
        getInorder(root,list);
        CreateBST(list,0,list.size()-1);
    }
    static class Info{
        boolean isBST;
        int max;
        int min;
        int size;
        public Info(int max,int min,int size,boolean isBST){
            this.max=max;
            this.min=min;
            this.size=size;
            this.isBST=isBST;
        }
    }
    public static int maxBST=0;
    public static Info largestBST(Node root){
        if(root==null){
            return new Info(Integer.MIN_VALUE,Integer.MAX_VALUE,0,true);
        }
        Info leftInfo=largestBST(root.left);
        Info rightInfo=largestBST(root.right);
        int size=leftInfo.size+rightInfo.size+1;
        int min=Math.min(root.data,Math.min(leftInfo.min,rightInfo.min));
        int max=Math.max(root.data,Math.max(leftInfo.max,rightInfo.max));
        if(root.data<=leftInfo.max || root.data>=rightInfo.min){
            return new Info(max,min,size,false);
        }
        if(leftInfo.isBST&&rightInfo.isBST){
            maxBST=Math.max(maxBST,size);
            return new Info(max,min,size,true);
        }
        return new Info(max,min,size,false);
    }
    public static Node mergeBST(Node root1,Node root2){
        ArrayList<Integer> list1=new ArrayList<>();
        ArrayList<Integer> list2=new ArrayList<>();
        getInorder(root1,list1);
        getInorder(root2,list2);
        ArrayList<Integer> merged=new ArrayList<>();
        int i=0;
        int j=0;
        while(i<list1.size() && j<list2.size()){
            if(list1.get(i)<list2.get(j)){
                merged.add(list1.get(i));
                i++;
            }
            else{
                merged.add(list2.get(j));
                j++;
            }
        }
        while(i<list1.size()){
            merged.add(list1.get(i));
            i++;
        }
        while(j<list2.size()){
            merged.add(list2.get(j));
            j++;
        }
        Node root=Create(merged,0,merged.size()-1);
        return root;

    }
    public static Node Create(ArrayList<Integer> list,int si,int ei){
        if(si>ei){
            return null;
        }
        int getMid=(si+ei)/2;
        Node root=new Node(list.get(getMid));
        root.left=Create(list,si,getMid-1);
        root.right=Create(list,getMid+1,ei);
        return root;
    }
    public static void main(String args[]){
        Node root1=new Node(2);
        root1.left=new Node(1);
        root1.right=new Node(4);
        Node root2=new Node(9);
        root2.left=new Node(3);
        root2.right=new Node(10);
        Node root=mergeBST(root1, root2);
        inorder(root);
    }

    // public static void main(String args[]){
    //     int arr[]={5,3,7,1,4,6,8};
    //     Node root=null;
    //     for(int i=0;i<arr.length;i++){
    //         root=Build(root,arr[i]);
    //     }
    //     inorder(root);
    //     System.out.println();
    //     if(IsValidBST(root, null,null)){
    //         System.out.println("Valid BST");
    //     }
    //     else{
    //         System.out.println("Not a valid BST");
    //     }
        
    // }
}
